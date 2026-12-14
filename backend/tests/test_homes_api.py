from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select

from backend.app.modules.auth.models import Company
from backend.app.modules.properties.matching import build_match_key
from backend.app.modules.properties.models import ModerationStatus, Property, PropertyClick

HOMES = "/api/v1/homes"
START = datetime(2026, 1, 1, tzinfo=timezone.utc)


@pytest.fixture
def add(session):
    """Adds one published listing; the company is created by name on first use."""
    companies: dict[str, Company] = {}
    count = 0

    async def _add(company: str | None = "Alfa", **overrides) -> Property:
        nonlocal count
        count += 1
        if company and company not in companies:
            companies[company] = Company(name=company)
            session.add(companies[company])
            await session.flush()
        values = {
            "title": "Apartamento claro", "description": "Apartamento claro com varanda e dois quartos.",
            "listing_type": "sale", "property_type": "apartment", "price_brl": 500000,
            "state": "SP", "city": "São Paulo", "neighborhood": "Pinheiros", "street": "Rua dos Pinheiros",
            "street_number": "450", "complement": "Apto 34", "postal_code": "05422-001",
            "bedrooms": 2, "bathrooms": 1, "parking_spaces": 1, "area_sqm": 64,
            "original_listing_url": f"https://agency.example/{count}",
            "moderation_status": ModerationStatus.APPROVED, "is_published": True,
            "created_at": START + timedelta(minutes=count),
            **overrides,
        }
        key_fields = ("listing_type", "property_type", "postal_code", "street_number", "complement")
        values.setdefault("match_key", build_match_key(**{field: values[field] for field in key_fields}))
        item = Property(**values, company_id=companies[company].id if company else None)
        session.add(item)
        await session.commit()
        return item

    return _add


async def search(client, **params) -> dict:
    response = await client.get(HOMES, params=params)
    assert response.status_code == 200, response.text
    return response.json()


async def test_same_home_from_three_agencies_is_one_result(client, add) -> None:
    await add("Alfa", price_brl=540000)
    cheapest = await add("Beta", price_brl=520000, complement="apartamento 34")
    await add("Gama", price_brl=560000, complement="ap. 034")
    body = await search(client)
    assert body["total"] == 1
    home = body["items"][0]
    assert home["id"] == str(cheapest.id)
    assert (home["min_price_brl"], home["max_price_brl"]) == ("520000.00", "560000.00")
    assert (home["company_count"], home["offer_count"]) == (3, 3)


async def test_single_offer_names_its_agency(client, add) -> None:
    await add("Alfa")
    home = (await search(client))["items"][0]
    assert (home["company_count"], home["company_name"]) == (1, "Alfa")


async def test_same_agency_twice_counts_once(client, add) -> None:
    await add("Alfa")
    await add("Alfa", price_brl=490000)
    home = (await search(client))["items"][0]
    assert (home["company_count"], home["offer_count"]) == (1, 2)


async def test_units_without_number_stay_apart(client, add) -> None:
    await add("Alfa", complement=None)
    await add("Beta", complement=None)
    assert (await search(client))["total"] == 2


async def test_home_matches_when_any_offer_matches_and_shows_that_price(client, add) -> None:
    await add("Alfa", price_brl=500000)
    await add("Beta", price_brl=600000)
    home = (await search(client, min_price=550000))["items"][0]
    assert home["min_price_brl"] == "600000.00"
    assert home["company_count"] == 2


@pytest.mark.parametrize("query", ["Sao Paulo", "são paulo", "PINHEIROS", "pinhei"])
async def test_location_search_ignores_accents_and_case(client, add, query) -> None:
    await add()
    assert (await search(client, q=query))["total"] == 1


@pytest.mark.parametrize("query", ["%", "_", "\\"])
async def test_wildcards_are_plain_text(client, add, query) -> None:
    await add()
    assert (await search(client, q=query))["total"] == 0


async def test_filters(client, add) -> None:
    await add("Alfa", bedrooms=3, bathrooms=2, parking_spaces=2, area_sqm=100)
    matching = (
        {"bedrooms": 3}, {"bathrooms": 2}, {"parking_spaces": 2}, {"min_area": 100},
        {"city": "sao paulo", "neighborhood": "pinheiros", "state": "sp"}, {"property_type": "apartment"},
    )
    missing = (
        {"bedrooms": 4}, {"bathrooms": 3}, {"parking_spaces": 3}, {"max_area": 99}, {"city": "Paulo"},
        {"property_type": "house"}, {"listing_type": "rent"}, {"min_companies": 2},
    )
    for params in matching:
        assert (await search(client, **params))["total"] == 1, params
    for params in missing:
        assert (await search(client, **params))["total"] == 0, params


async def test_unpublished_listings_never_appear(client, add) -> None:
    await add("Alfa", price_brl=500000)
    pending = await add("Beta", price_brl=1, moderation_status=ModerationStatus.PENDING, is_published=False)
    home = (await search(client))["items"][0]
    assert (home["min_price_brl"], home["company_count"]) == ("500000.00", 1)
    detail = (await client.get(f"{HOMES}/{home['id']}")).json()
    assert len(detail["offers"]) == 1
    assert (await client.get(f"{HOMES}/{pending.id}")).status_code == 404


async def test_pagination_counts_homes_not_listings(client, add) -> None:
    for unit in ("1", "2", "3"):
        await add("Alfa", complement=unit)
        await add("Beta", complement=unit)
    first = await search(client, page_size=2)
    assert (first["total"], len(first["items"])) == (3, 2)
    second = await search(client, page_size=2, page=2)
    ids = [item["id"] for item in first["items"] + second["items"]]
    assert len(set(ids)) == 3
    beyond = await search(client, page_size=2, page=9)
    assert (beyond["total"], beyond["items"]) == (3, [])


async def test_sorting(client, add) -> None:
    await add(complement="1", price_brl=300000, area_sqm=None)
    await add(complement="2", price_brl=100000, area_sqm=90)
    await add(complement="3", price_brl=200000, area_sqm=50)
    expected = {
        "price_asc": ["2", "3", "1"], "price_desc": ["1", "3", "2"],
        "area_desc": ["2", "3", "1"], "recent": ["3", "2", "1"],
    }
    for sort, order in expected.items():
        items = (await search(client, sort=sort))["items"]
        assert [item["complement"] for item in items] == order, sort


async def test_legacy_listing_without_address_or_agency(client, add) -> None:
    item = await add(None, postal_code=None, street_number=None, complement=None, street=None)
    home = (await search(client))["items"][0]
    assert (home["company_count"], home["company_name"]) == (1, None)
    assert (await client.get(f"{HOMES}/{item.id}")).status_code == 200


async def test_detail_lists_offers_from_cheapest(client, add) -> None:
    opened = await add("Alfa", price_brl=540000, title="Anúncio aberto", condo_fee_brl=800)
    await add("Beta", price_brl=520000)
    detail = (await client.get(f"{HOMES}/{opened.id}")).json()
    assert detail["title"] == "Anúncio aberto"
    assert [offer["company_name"] for offer in detail["offers"]] == ["Beta", "Alfa"]
    assert [offer["condo_fee_brl"] for offer in detail["offers"]] == [None, "800.00"]


async def test_places_suggest_cities_and_neighborhoods(client, add) -> None:
    await add("Alfa")
    await add("Beta")
    await add("Alfa", complement="90", neighborhood="São João")
    places = (await client.get("/api/v1/places", params={"q": "sao"})).json()
    assert places == [
        {"city": "São Paulo", "state": "SP", "neighborhood": None, "homes": 2},
        {"city": "São Paulo", "state": "SP", "neighborhood": "São João", "homes": 1},
    ]


async def clicks(session) -> int:
    return await session.scalar(select(func.count()).select_from(PropertyClick))


async def test_visit_redirects_to_stored_url_and_counts_once(client, session, add) -> None:
    item = await add()
    for _ in range(2):
        response = await client.get(f"/api/v1/properties/{item.id}/visit", params={"url": "https://evil.example"})
        assert response.status_code == 302
        assert response.headers["location"] == item.original_listing_url
    assert await clicks(session) == 1


async def test_visit_to_another_offer_counts_separately(client, session, add) -> None:
    for company in ("Alfa", "Beta"):
        item = await add(company)
        await client.get(f"/api/v1/properties/{item.id}/visit")
    assert await clicks(session) == 2


async def test_visit_by_robot_is_not_counted(client, session, add) -> None:
    item = await add()
    response = await client.get(f"/api/v1/properties/{item.id}/visit", headers={"User-Agent": "Googlebot/2.1"})
    assert response.status_code == 302
    assert await clicks(session) == 0


async def test_visit_to_unpublished_listing_is_refused(client, session, add) -> None:
    item = await add(is_published=False, moderation_status=ModerationStatus.PENDING)
    assert (await client.get(f"/api/v1/properties/{item.id}/visit")).status_code == 404
    assert await clicks(session) == 0
