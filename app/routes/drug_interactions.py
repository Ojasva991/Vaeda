"""
/drug-interactions routes.

Public (no login required, same reasoning as /emergency/nearby-hospitals
- this is informational, not tied to any saved user data), rate-limited
by IP.

- POST /check      one or more medicines: local India medicine overview for
                   each, plus pairwise interactions when there are two or
                   more. Purely deterministic - never calls an AI model.
- POST /more-info  web overview of ONE medicine (Wikipedia, or Gemini + Google
                   Search when GEMINI_SEARCH_MODEL is set), clearly labelled
                   and unverified. Falls back to a plain Google link.
"""

import time

from fastapi import APIRouter, Request

from app.ai.web_lookup import (
    WebLookupError,
    disclaimer_for,
    google_search_url,
    lookup_medicine_web,
)
from app.config import settings
from app.interactions.matcher import analyze
from app.interactions.medicines import REVIEW_STATUS
from app.models.drug_interaction import (
    DrugInteractionCheckRequest,
    DrugInteractionCheckResponse,
    InteractionMatchOut,
    MedicineInfoOut,
    MedicineItemOut,
    MoreInfoRequest,
    MoreInfoResponse,
    WebSourceOut,
)
from app.rate_limit import limiter
from app.storage.ai_usage_store import log_attempt

router = APIRouter(prefix="/drug-interactions", tags=["Drug Interactions"])

DISCLAIMER = (
    "Medicine overviews come from a short local list and interactions from a small, "
    "hand-picked list of well-known ones - this is NOT a comprehensive drug database. A "
    "combination not flagged here has simply not been checked against a complete "
    "reference - it does not mean it is safe. Always ask a pharmacist or doctor before "
    "starting, stopping, or combining any medicines."
)


@router.post("/check", response_model=DrugInteractionCheckResponse)
@limiter.limit(settings.RATE_LIMIT_DRUG_INTERACTIONS)
def check_drug_interactions(
    request: Request, payload: DrugInteractionCheckRequest
) -> DrugInteractionCheckResponse:
    analysis = analyze(payload.drugs)

    items: list[MedicineItemOut] = []
    unrecognized: list[str] = []
    not_checked: list[str] = []
    for drug in analysis.drugs:
        if drug.medicine is not None:
            status = "known"
            info = MedicineInfoOut(
                generic_name=drug.medicine.generic_name,
                brands=list(drug.medicine.brands),
                drug_class=drug.medicine.drug_class,
                used_for=drug.medicine.used_for,
                cautions=drug.medicine.cautions,
                components=list(drug.medicine.components),
                review_status=REVIEW_STATUS,
            )
        elif drug.recognized:
            status, info = "interaction_only", None
        else:
            status, info = "unknown", None
            unrecognized.append(drug.input_name)

        if drug.recognized and not drug.keys:
            not_checked.append(drug.input_name)
        items.append(
            MedicineItemOut(
                input_name=drug.input_name,
                status=status,
                medicine=info,
                interaction_checked=bool(drug.keys),
            )
        )

    return DrugInteractionCheckResponse(
        items=items,
        matches=[InteractionMatchOut(**vars(m)) for m in analysis.matches],
        unrecognized_drugs=unrecognized,
        not_interaction_checked=not_checked,
        disclaimer=DISCLAIMER,
    )


@router.post("/more-info", response_model=MoreInfoResponse)
@limiter.limit(settings.RATE_LIMIT_DRUG_INFO)
def drug_more_info(request: Request, payload: MoreInfoRequest) -> MoreInfoResponse:
    name = payload.name
    search_url = google_search_url(name)

    started = time.monotonic()
    try:
        info = lookup_medicine_web(name)
    except WebLookupError:
        log_attempt("web_lookup", False, int((time.monotonic() - started) * 1000))
        return MoreInfoResponse(
            name=name,
            available=False,
            summary=None,
            sources=[],
            search_url=search_url,
            disclaimer=disclaimer_for(None),
        )

    log_attempt(f"web_{info.provider}", True, int((time.monotonic() - started) * 1000))
    return MoreInfoResponse(
        name=name,
        available=True,
        provider=info.provider,
        summary=info.summary,
        sources=[WebSourceOut(title=s.title, url=s.url) for s in info.sources],
        search_url=search_url,
        disclaimer=disclaimer_for(info.provider),
    )
