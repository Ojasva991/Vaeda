"""
Web medicine overview, used when a medicine is not in the local list or the
person taps "More info". Three tiers, tried in this order:

1. Gemini + Google Search grounding   (ONLY if GEMINI_SEARCH_MODEL is set)
2. Wikipedia                          (free, no key)
3. nothing -> the caller shows a plain "Search on Google" link

Why: Google has no free official search API, and (as of Nov 2026) Google
Search grounding is not available on the Gemini FREE tier for Gemini 3 and
newer models, and gemini-2.5-flash may be retired for your key (HTTP 404).
So tier 1 is OFF by default; enable it only if you find a model that works
(or enable billing). Wikipedia text is CC BY-SA 4.0 - we always show the
source link as attribution.

Safety rules baked in:
- Gemini answers with no web sources are discarded (an unsourced answer is
  just the model's memory, which can be wrong).
- Wikipedia articles are accepted only if they look like a medicine article
  AND mention the name that was searched (we never guess which drug it is).
- The Gemini prompt forbids doses and personal advice.
- Results are cached in memory for a week. Every failure becomes
  WebLookupError; the caller falls back to the Google link, which always works.
"""

import json
import re
import time
from dataclasses import dataclass
from urllib.parse import quote, quote_plus, urlparse
from urllib.request import Request, urlopen

from app.config import settings

CACHE_TTL_SECONDS = 7 * 24 * 3600
MAX_CACHE_ENTRIES = 500
MAX_SUMMARY_CHARS = 1500
WIKI_SUMMARY_CHARS = 700
MAX_SOURCES = 5
WIKI_TIMEOUT_SECONDS = 8
USER_AGENT = "VaedaMediAssist/1.0 (health information app; medicine overview lookup)"

SYSTEM_PROMPT = (
    "You write short, plain-language overviews of medicines for ordinary people in India. "
    "Use ONLY information found in the search results. Cover, in 4 to 6 short sentences: "
    "what the medicine is (and, if it is a brand name, its main ingredient), what it is "
    "usually used for, and its most important cautions. "
    "Do NOT give doses, schedules, or advice about the reader's own situation. "
    "If you cannot clearly identify the medicine, say so plainly instead of guessing. "
    "End with: 'Ask a pharmacist or doctor before taking it.'"
)

DISCLAIMER_AI = (
    "Written by AI from Google Search results - not checked by a doctor or pharmacist, and "
    "it may be incomplete or wrong. Open the sources, and ask a pharmacist or doctor before "
    "taking, stopping or combining any medicine."
)
DISCLAIMER_WIKI = (
    "Text from Wikipedia (CC BY-SA 4.0), shown as written there. It is not checked by a "
    "doctor or pharmacist for this app and may be incomplete or out of date. Ask a "
    "pharmacist or doctor before taking, stopping or combining any medicine."
)
DISCLAIMER_NONE = "Ask a pharmacist or doctor before taking, stopping or combining any medicine."
DISCLAIMER = DISCLAIMER_AI  # kept for older imports

# Words that make a Wikipedia extract look like a medicine article.
_MEDICINE_WORDS = (
    "medication", "medicine", "drug", "pharmaceutical", "antibiotic", "analgesic", "antihistamine",
    "tablet", "inhibitor", "antidepressant", "anticoagulant", "vitamin", "supplement", "brand name",
    "hormone", "painkiller", "nsaid", "antiviral", "antifungal", "laxative", "antacid", "steroid",
    "corticosteroid", "antagonist", "agonist", "antipyretic", "statin", "diuretic", "anticonvulsant",
    "antipsychotic", "contraceptive", "antimalarial", "bronchodilator", "antiemetic", "blocker",
)


class WebLookupError(Exception):
    """The web lookup could not produce a usable, sourced answer."""


@dataclass(frozen=True)
class WebSource:
    title: str
    url: str


@dataclass(frozen=True)
class WebMedicineInfo:
    summary: str
    sources: tuple[WebSource, ...]
    model: str
    provider: str = "gemini"  # "gemini" | "wikipedia"


def disclaimer_for(provider: str | None) -> str:
    if provider == "wikipedia":
        return DISCLAIMER_WIKI
    if provider == "gemini":
        return DISCLAIMER_AI
    return DISCLAIMER_NONE


_CACHE: dict[str, tuple[float, WebMedicineInfo]] = {}
_client = None


def google_search_url(name: str) -> str:
    return "https://www.google.com/search?q=" + quote_plus(f"{name} medicine uses side effects")


# ----------------------------------------------------------------- tier 1: Gemini
def extract_sources(response) -> tuple[WebSource, ...]:
    """Pulls source links out of Gemini's grounding metadata (empty if there are none)."""
    try:
        candidate = response.candidates[0]
        metadata = getattr(candidate, "grounding_metadata", None)
        chunks = getattr(metadata, "grounding_chunks", None) or []
    except (AttributeError, IndexError, TypeError):
        return ()

    sources: list[WebSource] = []
    seen: set[str] = set()
    for chunk in chunks:
        web = getattr(chunk, "web", None)
        url = getattr(web, "uri", None) if web is not None else None
        if not url or url in seen:
            continue
        seen.add(url)
        title = getattr(web, "title", None) or urlparse(url).netloc or "Source"
        sources.append(WebSource(title=title, url=url))
        if len(sources) >= MAX_SOURCES:
            break
    return tuple(sources)


def _get_client():
    global _client
    if _client is None:
        from google import genai  # imported lazily so the app starts without the SDK key
        from google.genai import types

        _client = genai.Client(
            api_key=settings.GEMINI_API_KEY,
            # milliseconds; fail fast so the page can show the Google link instead
            http_options=types.HttpOptions(timeout=int(settings.AI_TIMEOUT_SECONDS * 1000)),
        )
    return _client


def _gemini_lookup(name: str, model: str) -> WebMedicineInfo:
    if not settings.GEMINI_API_KEY:
        raise WebLookupError("GEMINI_API_KEY is not configured")
    try:
        from google.genai import types

        response = _get_client().models.generate_content(
            model=model,
            contents=f'Medicine name: "{name}". Give the overview.',
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.2,
                tools=[types.Tool(google_search=types.GoogleSearch())],
            ),
        )
    except Exception as e:  # network, quota, 404 retired model, tool not allowed on this tier...
        raise WebLookupError(f"Gemini search call failed: {str(e)[:200]}") from e

    text = (response.text or "").strip()
    if not text:
        raise WebLookupError("Gemini returned an empty answer")
    sources = extract_sources(response)
    if not sources:
        raise WebLookupError("No web sources were returned, so the answer was discarded")
    return WebMedicineInfo(summary=text[:MAX_SUMMARY_CHARS], sources=sources, model=model, provider="gemini")


# -------------------------------------------------------------- tier 2: Wikipedia
def _http_get_json(url: str) -> dict:
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urlopen(request, timeout=WIKI_TIMEOUT_SECONDS) as response:  # noqa: S310 (fixed https hosts)
            return json.loads(response.read().decode("utf-8"))
    except Exception as e:
        raise WebLookupError(f"Wikipedia request failed: {str(e)[:120]}") from e


def _first_sentences(text: str, max_chars: int) -> str:
    text = " ".join(text.split())
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    return cut[: end + 1] if end > 200 else cut.rstrip() + "..."


def _name_tokens(name: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", name.lower()) if len(t) >= 4 and not t.isdigit()]


def _wikipedia_lookup(name: str) -> WebMedicineInfo:
    query = quote(f"{name} medication")
    search = _http_get_json(
        "https://en.wikipedia.org/w/api.php?action=query&list=search"
        f"&srsearch={query}&srlimit=3&format=json"
    )
    titles = [r.get("title", "") for r in search.get("query", {}).get("search", []) if r.get("title")]
    tokens = _name_tokens(name)

    for title in titles:
        summary = _http_get_json(
            "https://en.wikipedia.org/api/rest_v1/page/summary/"
            + quote(title.replace(" ", "_"), safe="")
        )
        if summary.get("type") == "disambiguation":
            continue
        extract = (summary.get("extract") or "").strip()
        if len(extract) < 60:
            continue
        lowered = extract.lower()
        if not any(word in lowered for word in _MEDICINE_WORDS):
            continue
        haystack = f"{title} {extract}".lower()
        if tokens:
            if not any(t in haystack for t in tokens):
                continue  # never guess: the article must mention what was searched
        elif title.lower() != name.strip().lower():
            continue
        page_url = (
            summary.get("content_urls", {}).get("desktop", {}).get("page")
            or "https://en.wikipedia.org/wiki/" + quote(title.replace(" ", "_"))
        )
        return WebMedicineInfo(
            summary=_first_sentences(extract, WIKI_SUMMARY_CHARS),
            sources=(WebSource(title=f"Wikipedia: {summary.get('title', title)}", url=page_url),),
            model="wikipedia",
            provider="wikipedia",
        )
    raise WebLookupError("Wikipedia had no matching medicine article")


# ------------------------------------------------------------------ entry point
def lookup_medicine_web(name: str) -> WebMedicineInfo:
    key = " ".join(name.lower().split())
    cached = _CACHE.get(key)
    if cached and time.time() - cached[0] < CACHE_TTL_SECONDS:
        return cached[1]

    errors: list[str] = []
    info: WebMedicineInfo | None = None

    model = (getattr(settings, "GEMINI_SEARCH_MODEL", "") or "").strip()
    if model:
        try:
            info = _gemini_lookup(name, model)
        except WebLookupError as e:
            errors.append(str(e))
    if info is None:
        try:
            info = _wikipedia_lookup(name)
        except WebLookupError as e:
            errors.append(str(e))
    if info is None:
        raise WebLookupError("; ".join(errors) or "no web source available")

    if len(_CACHE) >= MAX_CACHE_ENTRIES:
        _CACHE.pop(next(iter(_CACHE)))
    _CACHE[key] = (time.time(), info)
    return info
