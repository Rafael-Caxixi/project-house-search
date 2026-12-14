import pytest

from backend.scripts.seed_demo import ADMIN_EMAIL, AGENCY_EMAIL, DEMO_PASSWORD, HOMES, WAITING, require_development, seed


@pytest.mark.parametrize("app_env", ["production", "staging", ""])
def test_demo_data_is_refused_outside_development(app_env: str) -> None:
    with pytest.raises(SystemExit):
        require_development(app_env)


async def test_seed_twice_does_not_duplicate_and_groups_homes(client, session) -> None:
    assert await seed(session) > len(HOMES)
    assert await seed(session) == 0
    assert (await client.get("/api/v1/homes")).json()["total"] == len(HOMES)
    compared = (await client.get("/api/v1/homes", params={"min_companies": 2})).json()
    assert 0 < compared["total"] < len(HOMES)


async def test_demo_accounts_open_both_panels(client, session) -> None:
    await seed(session)
    for email, path, total in ((ADMIN_EMAIL, "moderation/pending", len(WAITING)), (AGENCY_EMAIL, "mine", None)):
        access = {"email": email, "password": DEMO_PASSWORD}
        assert (await client.post("/api/v1/auth/login", json=access)).status_code == 200
        found = (await client.get(f"/api/v1/properties/{path}")).json()["total"]
        assert found == total if total else found > 0
