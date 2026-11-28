VALID = {
    "anon_id": "abcd1234-efgh-5678",
    "terms_version": "2026-11-28",
    "privacy_version": "2026-11-28",
    "accepted_items": ["terms", "privacy", "not_medical_advice", "ai_processing", "age_18"],
    "platform": "web",
}


def test_consent_is_recorded_without_login(client):
    resp = client.post("/consent", json=VALID)
    assert resp.status_code == 200
    assert resp.json() == {"recorded": True}


def test_consent_rejected_when_a_required_item_is_missing(client):
    bad = {**VALID, "accepted_items": ["terms", "privacy"]}
    assert client.post("/consent", json=bad).status_code == 422


def test_consent_rejected_for_bad_anon_id(client):
    assert client.post("/consent", json={**VALID, "anon_id": "x"}).status_code == 422
    assert client.post("/consent", json={**VALID, "anon_id": "has spaces in it!!"}).status_code == 422


def test_consent_is_linked_to_the_account_when_logged_in(client, make_user):
    from app.storage.consent_store import ConsentRecord
    from app.storage.db import get_session

    headers, user_id, _ = make_user()
    resp = client.post("/consent", json={**VALID, "anon_id": "linked-user-0001"}, headers=headers)
    assert resp.status_code == 200
    session = get_session()
    try:
        row = session.query(ConsentRecord).filter_by(anon_id="linked-user-0001").one()
        assert row.user_id == user_id
        assert "age_18" in row.accepted_items
    finally:
        session.close()
