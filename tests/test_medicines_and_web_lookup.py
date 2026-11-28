"""Tests for the local India medicine list and the web-grounded "more info" lookup."""

import re
from types import SimpleNamespace

from app.ai import web_lookup
from app.interactions.matcher import analyze
from app.interactions.medicines import MEDICINES, find_medicine


def test_medicine_list_is_large_and_every_entry_is_complete():
    assert len(MEDICINES) >= 200
    for m in MEDICINES:
        assert m.generic_name and m.drug_class and m.used_for and m.cautions, m.generic_name


def test_no_duplicate_names_or_brands():
    seen = {}
    for m in MEDICINES:
        for name in (m.generic_name, *m.brands):
            key = " ".join(name.lower().replace("-", " ").split())
            assert key not in seen, f"{name!r} appears in {m.generic_name} and {seen[key]}"
            seen[key] = m.generic_name


def test_entries_never_contain_dose_numbers():
    dose = re.compile(r"\b\d+(\.\d+)?\s?(mg|mcg|g|ml|iu)\b", re.IGNORECASE)
    for m in MEDICINES:
        text = " ".join([m.used_for, m.cautions, m.drug_class])
        assert not dose.search(text), f"dose-like text in {m.generic_name}"


def test_brand_names_resolve_case_and_hyphen_insensitively():
    assert find_medicine("dolo 650").generic_name == "Paracetamol"
    assert find_medicine("ECOSPRIN").generic_name == "Aspirin"
    assert find_medicine("pan d").generic_name == "Pantoprazole + Domperidone"
    assert find_medicine("definitely-not-a-medicine") is None


def test_brand_names_reach_the_interaction_table():
    matches = analyze(["Ecosprin", "Warf"]).matches
    assert len(matches) == 1 and matches[0].severity == "MAJOR"


def test_combination_tablets_are_checked_by_component():
    matches = analyze(["Combiflam", "Warfarin"]).matches  # Combiflam contains ibuprofen
    assert len(matches) == 1


def test_class_mappings_do_not_invent_interactions():
    # clarithromycin + simvastatin is CYP3A4-specific; azithromycin must not inherit it
    assert analyze(["Azithral", "Zocor"]).matches == ()
    # corpus warfarin entries are warfarin-specific; DOACs must not inherit them
    assert analyze(["Xarelto", "Metrogyl"]).matches == ()


def test_known_medicine_without_interaction_data_is_listed_separately(client):
    resp = client.post("/drug-interactions/check", json={"drugs": ["Dolo 650", "Cetzine"]})
    body = resp.json()
    assert body["unrecognized_drugs"] == []
    assert set(body["not_interaction_checked"]) == {"Dolo 650", "Cetzine"}


def test_unknown_medicine_is_marked_unknown(client):
    resp = client.post("/drug-interactions/check", json={"drugs": ["zzz-not-real"]})
    item = resp.json()["items"][0]
    assert item["status"] == "unknown" and item["medicine"] is None


def test_more_info_returns_sourced_summary(client, monkeypatch):
    info = web_lookup.WebMedicineInfo(
        summary="Example summary.",
        sources=(web_lookup.WebSource(title="example.org", url="https://example.org/x"),),
        model="test-model",
    )
    monkeypatch.setattr("app.routes.drug_interactions.lookup_medicine_web", lambda name: info)
    resp = client.post("/drug-interactions/more-info", json={"name": "Somedrug"})
    body = resp.json()
    assert resp.status_code == 200 and body["available"] is True
    assert body["provider"] == "gemini"
    assert body["sources"][0]["url"] == "https://example.org/x"
    assert "google.com/search" in body["search_url"]
    assert "not checked by a doctor" in body["disclaimer"].lower()


def test_more_info_falls_back_to_google_link_when_lookup_fails(client, monkeypatch):
    def boom(name):
        raise web_lookup.WebLookupError("quota")

    monkeypatch.setattr("app.routes.drug_interactions.lookup_medicine_web", boom)
    body = client.post("/drug-interactions/more-info", json={"name": "Somedrug"}).json()
    assert body["available"] is False and body["summary"] is None
    assert "google.com/search" in body["search_url"]


def test_extract_sources_dedupes_and_tolerates_missing_metadata():
    def web(uri, title=None):
        return SimpleNamespace(web=SimpleNamespace(uri=uri, title=title))

    response = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                grounding_metadata=SimpleNamespace(
                    grounding_chunks=[
                        web("https://a.org/1", "A"),
                        web("https://a.org/1", "A"),
                        web("https://b.org/2"),
                    ]
                )
            )
        ]
    )
    sources = web_lookup.extract_sources(response)
    assert [s.url for s in sources] == ["https://a.org/1", "https://b.org/2"]
    assert sources[1].title == "b.org"
    assert web_lookup.extract_sources(SimpleNamespace(candidates=[])) == ()


def _no_wikipedia(monkeypatch):
    def nothing(name):
        raise web_lookup.WebLookupError("no wikipedia in tests")

    monkeypatch.setattr(web_lookup, "_wikipedia_lookup", nothing)


def test_gemini_answers_without_web_sources_are_discarded(monkeypatch):
    web_lookup._CACHE.clear()
    monkeypatch.setattr(web_lookup.settings, "GEMINI_SEARCH_MODEL", "test-model", raising=False)
    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kw: SimpleNamespace(
                text="Confident but unsourced.", candidates=[]
            )
        )
    )
    monkeypatch.setattr(web_lookup, "_get_client", lambda: fake_client)
    _no_wikipedia(monkeypatch)
    try:
        web_lookup.lookup_medicine_web("unsourced-drug")
        raised = False
    except web_lookup.WebLookupError:
        raised = True
    assert raised


def _fake_wikipedia(monkeypatch, titles, pages):
    from urllib.parse import quote

    def fake_get(url):
        if "list=search" in url:
            return {"query": {"search": [{"title": t} for t in titles]}}
        for title, data in pages.items():
            if quote(title.replace(" ", "_"), safe="") in url:
                return data
        raise web_lookup.WebLookupError("404")

    monkeypatch.setattr(web_lookup, "_http_get_json", fake_get)


PARACETAMOL = {
    "type": "standard",
    "title": "Paracetamol",
    "extract": (
        "Paracetamol, also known as acetaminophen, is a medication used to treat pain and fever. "
        "It is typically used for mild to moderate pain."
    ),
    "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Paracetamol"}},
}


def test_wikipedia_tier_returns_attributed_summary(monkeypatch):
    web_lookup._CACHE.clear()
    monkeypatch.setattr(web_lookup.settings, "GEMINI_SEARCH_MODEL", "", raising=False)
    _fake_wikipedia(monkeypatch, ["Paracetamol"], {"Paracetamol": PARACETAMOL})
    info = web_lookup.lookup_medicine_web("Paracetamol")
    assert info.provider == "wikipedia"
    assert info.sources[0].url == "https://en.wikipedia.org/wiki/Paracetamol"
    assert info.sources[0].title.startswith("Wikipedia")
    assert "CC BY-SA" in web_lookup.disclaimer_for("wikipedia")


def test_wikipedia_never_guesses_a_different_drug(monkeypatch):
    web_lookup._CACHE.clear()
    monkeypatch.setattr(web_lookup.settings, "GEMINI_SEARCH_MODEL", "", raising=False)
    # the search returns Paracetamol, but we asked about something else entirely
    _fake_wikipedia(monkeypatch, ["Paracetamol"], {"Paracetamol": PARACETAMOL})
    try:
        web_lookup.lookup_medicine_web("zzqqxx-brandname")
        raised = False
    except web_lookup.WebLookupError:
        raised = True
    assert raised


def test_wikipedia_rejects_disambiguation_and_non_medicine_pages(monkeypatch):
    web_lookup._CACHE.clear()
    monkeypatch.setattr(web_lookup.settings, "GEMINI_SEARCH_MODEL", "", raising=False)
    pages = {
        "Dolo": {"type": "disambiguation", "title": "Dolo", "extract": "Dolo may refer to many things in the world and places."},
        "Dolo Town": {"type": "standard", "title": "Dolo Town", "extract": "Dolo is a town located in the region of the country with a long history of trade."},
    }
    _fake_wikipedia(monkeypatch, ["Dolo", "Dolo Town"], pages)
    try:
        web_lookup.lookup_medicine_web("Dolo")
        raised = False
    except web_lookup.WebLookupError:
        raised = True
    assert raised


def test_falls_back_to_wikipedia_when_gemini_search_fails(monkeypatch):
    web_lookup._CACHE.clear()
    monkeypatch.setattr(web_lookup.settings, "GEMINI_SEARCH_MODEL", "retired-model", raising=False)

    def boom(name, model):
        raise web_lookup.WebLookupError("404 model not found")

    monkeypatch.setattr(web_lookup, "_gemini_lookup", boom)
    _fake_wikipedia(monkeypatch, ["Paracetamol"], {"Paracetamol": PARACETAMOL})
    assert web_lookup.lookup_medicine_web("Paracetamol").provider == "wikipedia"
