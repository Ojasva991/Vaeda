"""
POST /consent - records that a person accepted the Terms, Privacy Policy and
the medical / AI-processing notices (see frontend/src/components/ConsentGate.jsx).

Public (the consent screen appears before anyone logs in). Optional login:
if a valid token is sent, the record is linked to that account.
Rate-limited by IP. The server REJECTS a record that is missing any required
item, so the log can never contain a partial consent.
"""

import re
from typing import Optional

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field, field_validator

from app.auth.dependencies import get_optional_user_id
from app.rate_limit import limiter
from app.storage.consent_store import save_consent

router = APIRouter(prefix="/consent", tags=["Consent"])

REQUIRED_ITEMS = {"terms", "privacy", "not_medical_advice", "ai_processing", "age_18"}
_ANON_ID = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


class ConsentRequest(BaseModel):
    anon_id: str
    terms_version: str = Field(..., min_length=1, max_length=20)
    privacy_version: str = Field(..., min_length=1, max_length=20)
    accepted_items: list[str] = Field(..., max_length=20)
    platform: Optional[str] = Field(default=None, max_length=20)

    @field_validator("anon_id")
    @classmethod
    def _valid_anon_id(cls, value: str) -> str:
        if not _ANON_ID.match(value):
            raise ValueError("Invalid anon_id")
        return value

    @field_validator("accepted_items")
    @classmethod
    def _all_required(cls, value: list[str]) -> list[str]:
        missing = REQUIRED_ITEMS - set(value)
        if missing:
            raise ValueError(f"Missing required consent items: {', '.join(sorted(missing))}")
        return value


class ConsentResponse(BaseModel):
    recorded: bool


@router.post("", response_model=ConsentResponse)
@limiter.limit("10/minute")
def record_consent(
    request: Request,
    payload: ConsentRequest,
    user_id: Optional[str] = Depends(get_optional_user_id),
) -> ConsentResponse:
    save_consent(
        anon_id=payload.anon_id,
        user_id=user_id,
        terms_version=payload.terms_version,
        privacy_version=payload.privacy_version,
        accepted_items=payload.accepted_items,
        platform=payload.platform,
    )
    return ConsentResponse(recorded=True)
