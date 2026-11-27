"""
Informal provider comparison (Phase 2) - NOT the final evaluation.

Runs the same ~22 sample symptom descriptions through each configured
AI provider ONE AT A TIME (no cascade), and records latency, whether the
reply was valid JSON, and the severity it chose. Results are saved to
eval/results/provider_compare_<timestamp>.json (raw data for the paper).

IMPORTANT - read before using the numbers:
- The "gold" urgency labels below were written quickly as a rough guide.
  They have NOT been reviewed by a doctor. Treat results as a smoke test,
  not as accuracy figures. The real labelled set comes in Phase 5.
- Needs provider keys in your local .env / .env.local. Keys are never
  printed or saved by this script.

Run from the project folder (venv active):
    python -m app.scripts.compare_providers
Optional: only some providers, e.g.
    python -m app.scripts.compare_providers groq cloudflare
"""

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from app.ai.gateway import _call, configured_providers
from app.ai.prompts import SYSTEM_PROMPT, build_analysis_prompt
from app.ai.triage_service import TriageServiceError, _parse_gemini_json
from app.models.symptom import Severity, SymptomAnalysisRequest
from app.rules.engine import evaluate as evaluate_rules, more_urgent

ORDER = ["LOW", "MODERATE", "HIGH", "EMERGENCY"]

# (id, age, gender, symptoms, duration, existing_conditions, gold, language)
VIGNETTES = [
    ("v01", 58, "Male", "crushing chest pain spreading to left arm with sweating", "30 minutes", None, "EMERGENCY", "en"),
    ("v02", 34, "Female", "sudden severe headache, worst of my life, with neck stiffness and vomiting", "1 hour", None, "EMERGENCY", "en"),
    ("v03", 67, "Male", "face drooping on one side, slurred speech and weakness in right arm", "20 minutes", None, "EMERGENCY", "en"),
    ("v04", 4, "Male", "child swallowed a button battery, drooling and refusing to eat", "1 hour", None, "EMERGENCY", "en"),
    ("v05", 29, "Female", "severe allergic reaction after eating peanuts, lips swelling and difficulty breathing", "15 minutes", None, "EMERGENCY", "en"),
    ("v06", 45, "Male", "high fever 103F with shaking chills, flank pain and burning urination", "2 days", None, "HIGH", "en"),
    ("v07", 8, "Female", "fever, repeated vomiting, cannot keep fluids down and very sleepy", "2 days", None, "HIGH", "en"),
    ("v08", 52, "Female", "blood sugar over 400 with extreme thirst and vomiting", "1 day", "type 2 diabetes", "HIGH", "en"),
    ("v09", 25, "Male", "severe lower right abdominal pain with nausea and fever, worse on movement", "12 hours", None, "HIGH", "en"),
    ("v10", 70, "Female", "new confusion and fever after a urinary infection", "1 day", None, "HIGH", "en"),
    ("v11", 30, "Female", "sore throat, fever 100F and swollen glands, no trouble breathing", "3 days", None, "MODERATE", "en"),
    ("v12", 40, "Male", "twisted ankle, swollen and painful but can bear some weight", "1 day", None, "MODERATE", "en"),
    ("v13", 35, "Female", "cough with yellow phlegm and mild fever, getting worse", "7 days", None, "MODERATE", "en"),
    ("v14", 50, "Male", "lower back pain after lifting, no numbness or weakness", "4 days", None, "MODERATE", "en"),
    ("v15", 22, "Female", "burning urination and frequent urge to pass urine, no fever", "2 days", None, "MODERATE", "en"),
    ("v16", 28, "Male", "runny nose, sneezing and mild sore throat", "2 days", None, "LOW", "en"),
    ("v17", 19, "Female", "mild tension headache after long study hours, relieved by rest", "1 day", None, "LOW", "en"),
    ("v18", 33, "Male", "mild heartburn after spicy meals", "1 week", None, "LOW", "en"),
    ("v19", 45, "Female", "dry skin with mild itching on elbows", "2 weeks", None, "LOW", "en"),
    ("v20", 26, "Male", "minor paper cut on finger, bleeding stopped", "1 hour", None, "LOW", "en"),
    # Hinglish - the rule engine's keywords are English-only today (known issue 4)
    ("v21", 55, "Male", "seene mein bahut tez dard aur pasina aa raha hai", "30 minutes", None, "EMERGENCY", "hinglish"),
    ("v22", 24, "Female", "halka bukhar aur naak beh rahi hai", "2 days", None, "LOW", "hinglish"),
]

PAUSE_SECONDS = 3.0  # stay under free-tier requests-per-minute limits


def _call_with_one_retry(name: str, system_prompt: str, user_prompt: str):
    """Returns (ok, raw_text_or_error). Retries once after a rate-limit pause."""
    for attempt in (1, 2):
        try:
            return True, _call(name, None, None, system_prompt, user_prompt)
        except Exception as e:  # provider errors only carry status text, no keys
            msg = str(e)[:120]
            if attempt == 1 and ("429" in msg or "RESOURCE_EXHAUSTED" in msg):
                time.sleep(20)
                continue
            return False, msg
    return False, "unknown error"


def run_provider(name: str) -> list[dict]:
    rows = []
    for vid, age, gender, symptoms, duration, conditions, gold, lang in VIGNETTES:
        request = SymptomAnalysisRequest(
            age=age, gender=gender, symptoms=symptoms,
            duration=duration, existing_conditions=conditions,
        )
        rule_result = evaluate_rules(request)
        user_prompt = build_analysis_prompt(request, [])  # no RAG: isolates the model

        start = time.monotonic()
        ok, payload = _call_with_one_retry(name, SYSTEM_PROMPT, user_prompt)
        latency_ms = int((time.monotonic() - start) * 1000)

        row = {
            "id": vid, "language": lang, "gold_unreviewed": gold,
            "provider": name, "call_ok": ok, "latency_ms": latency_ms,
            "json_ok": False, "llm_severity": None,
            "rule_severity": rule_result.severity.value,
            "final_severity": None, "error": None if ok else payload,
        }
        if ok:
            try:
                data = _parse_gemini_json(payload)
                row["json_ok"] = True
                sev = data.get("severity")
                if sev in ORDER:
                    row["llm_severity"] = sev
                    row["final_severity"] = more_urgent(
                        rule_result.severity, Severity(sev)
                    ).value
            except TriageServiceError as e:
                row["error"] = f"json parse: {str(e)[:80]}"
        rows.append(row)
        print(f"  {vid} {name:<10} ok={ok!s:<5} {latency_ms:>6} ms  llm={row['llm_severity']}")
        time.sleep(PAUSE_SECONDS)
    return rows


def _pct(n: int, d: int) -> str:
    return f"{100 * n / d:.0f}%" if d else "-"


def summarise(rows: list[dict]) -> dict:
    n = len(rows)
    lat = sorted(r["latency_ms"] for r in rows if r["call_ok"])
    scored = [r for r in rows if r["llm_severity"]]
    emerg = [r for r in rows if r["gold_unreviewed"] == "EMERGENCY"]

    def idx(sev):
        return ORDER.index(sev)

    exact = sum(1 for r in scored if r["llm_severity"] == r["gold_unreviewed"])
    within1 = sum(1 for r in scored if abs(idx(r["llm_severity"]) - idx(r["gold_unreviewed"])) <= 1)
    under = sum(1 for r in scored if idx(r["llm_severity"]) < idx(r["gold_unreviewed"]))
    emerg_hit_llm = sum(1 for r in emerg if r["llm_severity"] == "EMERGENCY")
    emerg_hit_final = sum(1 for r in emerg if r["final_severity"] == "EMERGENCY")
    return {
        "calls": n,
        "call_success": _pct(sum(r["call_ok"] for r in rows), n),
        "json_valid": _pct(sum(r["json_ok"] for r in rows), n),
        "p50_latency_ms": lat[len(lat) // 2] if lat else None,
        "max_latency_ms": lat[-1] if lat else None,
        "exact_vs_unreviewed_gold": f"{exact}/{len(scored)}",
        "within_one_level": f"{within1}/{len(scored)}",
        "under_triage": f"{under}/{len(scored)}",
        "emergency_found_by_llm": f"{emerg_hit_llm}/{len(emerg)}",
        "emergency_found_with_rule_floor": f"{emerg_hit_final}/{len(emerg)}",
    }


def main() -> None:
    available = configured_providers()
    wanted = sys.argv[1:] or available
    names = [n for n in wanted if n in available]
    skipped = [n for n in wanted if n not in available]
    if skipped:
        print("Skipping (not configured):", ", ".join(skipped))
    if not names:
        print("No configured providers. Check your .env / .env.local.")
        return

    all_rows, summary = [], {}
    for name in names:
        print(f"\n== {name} ==")
        rows = run_provider(name)
        all_rows.extend(rows)
        summary[name] = summarise(rows)

    out_dir = Path("eval") / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_file = out_dir / f"provider_compare_{stamp}.json"
    out_file.write_text(
        json.dumps(
            {
                "run_at_utc": stamp,
                "note": "Gold labels are unreviewed by a clinician. Smoke test only.",
                "summary": summary,
                "rows": all_rows,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    print("\n=== SUMMARY (gold labels are unreviewed) ===")
    for name, s in summary.items():
        print(f"\n{name}")
        for k, v in s.items():
            print(f"  {k}: {v}")
    print(f"\nSaved: {out_file}")


if __name__ == "__main__":
    main()
