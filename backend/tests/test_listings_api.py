from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from backend.app.modules.properties.models import Property, PropertyClick

API = "/api/v1/properties"


def listing(**overrides) -> dict:
    return {
        "title": "Apartamento claro", "description": "Apartamento claro com varanda e dois quartos.",
        "listing_type": "sale", "property_type": "apartment", "price_brl": "500000.00", "state": "sp",
        "city": "São Paulo", "neighborhood": "Pinheiros", "street": "Rua dos Pinheiros", "street_number": "450",
        "complement": "Apto 34", "postal_code": "05422-001", "bedrooms": 2, "bathrooms": 1,
        "original_listing_url": "https://agency.example/1", **overrides,
    }


async def create(agency, **overrides) -> dict:
    response = await agency.post(API, json=listing(**overrides))
    assert response.status_code == 201, response.text
    return response.json()


async def review(admin, item: dict, status="approved", **extra):
    return await admin.patch(
        f"{API}/{item['id']}/moderation", json={"status": status, "reviewed_version": item["updated_at"], **extra},
    )


async def publish(agency, admin, **overrides) -> dict:
    response = await review(admin, await create(agency, **overrides))
    assert response.status_code == 200, response.text
    return response.json()


async def public_total(client) -> int:
    return (await client.get("/api/v1/homes")).json()["total"]


async def test_listing_goes_public_only_after_approval(client, make_agency, admin) -> None:
    agency = await make_agency()
    item = await create(agency)
    assert await public_total(client) == 0
    queue = (await admin.get(f"{API}/moderation/pending")).json()
    assert (queue["total"], queue["items"][0]["id"]) == (1, item["id"])
    assert (await review(admin, item)).status_code == 200
    assert await public_total(client) == 1


@pytest.mark.parametrize("change", [{"price_brl": "480000.00"}, {"condo_fee_brl": "900.00"}, {"iptu_yearly_brl": "1200.00"}, {}])
async def test_price_and_fees_change_without_new_review(client, make_agency, admin, change) -> None:
    agency = await make_agency()
    item = await publish(agency, admin)
    updated = await agency.put(f"{API}/{item['id']}", json=listing(**change))
    assert updated.json()["moderation_status"] == "approved"
    assert await public_total(client) == 1


@pytest.mark.parametrize("change", [{"title": "Outro título"}, {"image_urls": ["https://fotos.example/a.jpg"]}, {"price_brl": "1.00", "bedrooms": 3}])
async def test_any_other_change_returns_to_review(client, make_agency, admin, change) -> None:
    agency = await make_agency()
    item = await publish(agency, admin)
    updated = await agency.put(f"{API}/{item['id']}", json=listing(**change))
    assert updated.json()["moderation_status"] == "pending"
    assert await public_total(client) == 0


async def test_rejected_listing_returns_to_review_after_any_edit(make_agency, admin) -> None:
    agency = await make_agency()
    item = await create(agency)
    rejected = (await review(admin, item, "rejected", rejection_reason="O preço está errado.")).json()
    assert (rejected["moderation_status"], rejected["rejection_reason"]) == ("rejected", "O preço está errado.")
    updated = (await agency.put(f"{API}/{item['id']}", json=listing(price_brl="510000.00"))).json()
    assert (updated["moderation_status"], updated["rejection_reason"]) == ("pending", None)


async def test_rejection_needs_a_reason(make_agency, admin) -> None:
    item = await create(await make_agency())
    assert (await review(admin, item, "rejected")).status_code == 422
    assert (await review(admin, item, "rejected", rejection_reason="     ")).status_code == 422


async def test_listing_changed_during_review_is_not_approved(client, make_agency, admin) -> None:
    agency = await make_agency()
    seen = await create(agency)
    changed = (await agency.put(f"{API}/{seen['id']}", json=listing(title="Conteúdo trocado"))).json()
    assert (await review(admin, seen)).status_code == 409
    assert await public_total(client) == 0
    assert (await review(admin, changed)).status_code == 200


async def test_moving_the_address_leaves_the_old_group(client, make_agency, admin) -> None:
    first, second = await make_agency(), await make_agency()
    await publish(first, admin)
    item = await publish(second, admin)
    assert await public_total(client) == 1
    moved = (await second.put(f"{API}/{item['id']}", json=listing(complement="Apto 35"))).json()
    await review(admin, moved)
    assert await public_total(client) == 2


async def test_queue_shows_matches_and_keep_separate_is_respected(client, make_agency, admin) -> None:
    first, second = await make_agency("Alfa"), await make_agency("Beta")
    await publish(first, admin)
    item = await create(second, complement="apartamento 34")
    queued = (await admin.get(f"{API}/moderation/pending")).json()["items"][0]
    assert queued["company_name"] == "Beta"
    assert [match["company_name"] for match in queued["matches"]] == ["Alfa"]
    await review(admin, item, keep_separate=True)
    assert await public_total(client) == 2
    # The decision survives a later edit and the administrator can undo it.
    edited = (await second.put(f"{API}/{item['id']}", json=listing(title="Novo título"))).json()
    assert (await admin.get(f"{API}/moderation/pending")).json()["items"][0]["keep_separate"] is True
    await review(admin, edited, keep_separate=False)
    assert await public_total(client) == 1


async def test_agency_never_reaches_another_agency_listing(client, make_agency, admin) -> None:
    owner, stranger = await make_agency(), await make_agency()
    item = await publish(owner, admin)
    assert (await stranger.get(f"{API}/mine")).json()["total"] == 0
    assert (await stranger.get(f"{API}/mine/{item['id']}")).status_code == 404
    assert (await stranger.put(f"{API}/{item['id']}", json=listing(price_brl="1.00"))).status_code == 404
    assert (await stranger.delete(f"{API}/{item['id']}")).status_code == 404
    assert (await owner.get(f"{API}/mine/{item['id']}")).json()["price_brl"] == "500000.00"


async def test_roles_and_csrf(client, make_agency, make_person, admin) -> None:
    agency, person = await make_agency(), await make_person()
    item = await create(agency)
    assert (await client.post(API, json=listing())).status_code in (401, 403)
    assert (await person.post(API, json=listing())).status_code == 403
    assert (await person.get(f"{API}/mine")).status_code == 403
    assert (await review(agency, item)).status_code == 403
    assert (await agency.get(f"{API}/moderation/pending")).status_code == 403
    for blocked in (agency.put(f"{API}/{item['id']}", json=listing(), headers={"X-CSRF-Token": "x"}),
                    agency.delete(f"{API}/{item['id']}", headers={"X-CSRF-Token": "x"})):
        assert (await blocked).status_code == 403


async def test_clicks_of_the_last_30_days_and_deletion(client, session, make_agency, admin) -> None:
    agency = await make_agency()
    item = await publish(agency, admin)
    await client.get(f"{API}/{item['id']}/visit")
    company_id = await session.scalar(select(Property.company_id).where(Property.id == item["id"]))
    old = datetime.now(timezone.utc) - timedelta(days=31)
    session.add(PropertyClick(property_id=item["id"], company_id=company_id, created_at=old))
    await session.commit()
    assert (await agency.get(f"{API}/mine")).json()["items"][0]["clicks_30d"] == 1
    assert (await agency.delete(f"{API}/{item['id']}")).status_code == 204
    assert await public_total(client) == 0
    remaining = (await session.execute(select(PropertyClick.property_id, PropertyClick.company_id))).all()
    assert remaining == [(None, company_id), (None, company_id)]


@pytest.mark.parametrize("change", [
    {"original_listing_url": "https://agency.example/" + "a" * 2048},
    {"original_listing_url": "javascript:alert(1)"},
    {"image_url": "https://agency.example/" + "a" * 2048},
    {"image_urls": ["https://agency.example/" + "a" * 2048]},
    {"image_urls": ["https://agency.example/a.jpg"] * 11},
])
async def test_unusable_links_are_refused(make_agency, change) -> None:
    assert (await (await make_agency()).post(API, json=listing(**change))).status_code == 422
