"""
Data models for the /drug-interactions routes.

See app/interactions/corpus.py for the crucial scope note: interactions
are checked against a small, hand-curated list, not a comprehensive
database. The response model deliberately has no single "is_safe: bool"
field - a boolean like that invites being read as a guarantee, which
this feature can never honestly give.
"""

from pydantic import BaseModel, Field, field_validator


class DrugInteractionCheckRequest(BaseModel):
    drugs: list[str] = Field(
        ...,
        min_length=1,
        max_length=10,
        description="One or more medicine names. With two or more, pairs are checked.",
    )

    @field_validator("drugs")
    @classmethod
    def _validate_drugs(cls, value: list[str]) -> list[str]:
        cleaned = [d.strip()[:80] for d in value if d.strip()]
        if len(cleaned) < 1:
            raise ValueError("Enter at least one medicine name.")
        return cleaned


class InteractionMatchOut(BaseModel):
    drug_a: str
    drug_b: str
    severity: str  # "MODERATE" | "MAJOR"
    description: str


class MedicineInfoOut(BaseModel):
    generic_name: str
    brands: list[str] = Field(default_factory=list)
    drug_class: str
    used_for: str
    cautions: str
    components: list[str] = Field(default_factory=list)
    review_status: str = "unreviewed"


class MedicineItemOut(BaseModel):
    input_name: str
    # "known"            - found in the local India medicine list (info below)
    # "interaction_only" - only in the interaction table (no overview text)
    # "unknown"          - not in either list; the app may look it up on the web
    status: str
    medicine: MedicineInfoOut | None = None
    interaction_checked: bool = False


class DrugInteractionCheckResponse(BaseModel):
    items: list[MedicineItemOut] = Field(default_factory=list)
    matches: list[InteractionMatchOut]
    unrecognized_drugs: list[str] = Field(
        default_factory=list,
        description=(
            "Names that are in neither our medicine list nor our interaction list. "
            "These were NOT checked, which is different from being checked and found safe."
        ),
    )
    not_interaction_checked: list[str] = Field(
        default_factory=list,
        description="Known medicines that have no entries in the interaction list.",
    )
    disclaimer: str


class MoreInfoRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)

    @field_validator("name")
    @classmethod
    def _clean(cls, value: str) -> str:
        cleaned = " ".join(value.split())
        if not cleaned:
            raise ValueError("Enter a medicine name.")
        return cleaned


class WebSourceOut(BaseModel):
    title: str
    url: str


class MoreInfoResponse(BaseModel):
    name: str
    available: bool  # False when the web lookup could not be done (quota, error, no sources)
    provider: str | None = None  # "gemini" | "wikipedia" | None
    summary: str | None = None
    sources: list[WebSourceOut] = Field(default_factory=list)
    search_url: str  # plain Google search link - always works, costs nothing
    disclaimer: str
