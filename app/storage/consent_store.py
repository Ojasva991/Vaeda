"""
Storage for user consent records (Terms of Use, Privacy Policy, medical
disclaimer, AI-processing notice, age confirmation).

Defined in its own module (not app/storage/models.py) so adding it needs no
edit to existing files. The table is created automatically at startup
(Base.metadata.create_all) because app/routes/consent.py imports this module.

Why a log of rows instead of one flag: if consent is ever questioned we need
to show WHAT text version the person agreed to and WHEN. Each acceptance is a
new row; nothing is updated or deleted.
"""

from sqlalchemy import JSON, Column, DateTime, Integer, String, func

from app.storage.db import Base, get_session


class ConsentRecord(Base):
    __tablename__ = "consent_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # Random id the app generates on the device; lets a record exist before login.
    anon_id = Column(String(64), nullable=False, index=True)
    # Filled only when the person was logged in at the moment they accepted.
    user_id = Column(String(24), nullable=True, index=True)
    terms_version = Column(String(20), nullable=False)
    privacy_version = Column(String(20), nullable=False)
    accepted_items = Column(JSON, nullable=False)  # e.g. ["terms", "privacy", ...]
    platform = Column(String(20), nullable=True)  # "web" | "android" | "ios"
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


def save_consent(
    *,
    anon_id: str,
    user_id: str | None,
    terms_version: str,
    privacy_version: str,
    accepted_items: list[str],
    platform: str | None,
) -> None:
    session = get_session()
    try:
        session.add(
            ConsentRecord(
                anon_id=anon_id,
                user_id=user_id,
                terms_version=terms_version,
                privacy_version=privacy_version,
                accepted_items=sorted(set(accepted_items)),
                platform=platform,
            )
        )
        session.commit()
    finally:
        session.close()
