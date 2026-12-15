from backend.tests.test_listings_api import API, create, listing, publish, review

FAVORITES = "/api/v1/favorites"


async def saved(person) -> list[dict]:
    response = await person.get(FAVORITES)
    assert response.status_code == 200, response.text
    return response.json()


async def test_two_offers_of_one_home_are_one_favorite(make_agency, make_person, admin) -> None:
    first = await publish(await make_agency("Alfa"), admin)
    second = await publish(await make_agency("Beta"), admin, price_brl="490000.00")
    person = await make_person()
    for item in (first, second, first):
        assert (await person.post(f"{FAVORITES}/{item['id']}")).status_code == 204
    entries = await saved(person)
    assert len(entries) == 1
    assert (entries[0]["home"]["company_count"], entries[0]["home"]["min_price_brl"]) == (2, "490000.00")
    # Removing through the other offer removes the home.
    assert (await person.delete(f"{FAVORITES}/{second['id']}")).status_code == 204
    assert await saved(person) == []


async def test_deleted_listing_stays_as_unavailable_and_can_be_removed(make_agency, make_person, admin) -> None:
    agency, person = await make_agency(), await make_person()
    item = await publish(agency, admin)
    await person.post(f"{FAVORITES}/{item['id']}")
    await agency.delete(f"{API}/{item['id']}")
    entry = (await saved(person))[0]
    assert (entry["title"], entry["home"]) == (item["title"], None)
    assert (await person.delete(f"{FAVORITES}/entries/{entry['id']}")).status_code == 204
    assert await saved(person) == []


async def test_home_stays_available_while_another_offer_remains(make_agency, make_person, admin) -> None:
    agency, person = await make_agency("Alfa"), await make_person()
    item = await publish(agency, admin)
    await publish(await make_agency("Beta"), admin)
    await person.post(f"{FAVORITES}/{item['id']}")
    await agency.delete(f"{API}/{item['id']}")
    assert (await saved(person))[0]["home"]["company_name"] == "Beta"


async def test_favorite_follows_a_listing_that_changed_group(make_agency, make_person, admin) -> None:
    agency, person = await make_agency(), await make_person()
    item = await publish(agency, admin)
    await person.post(f"{FAVORITES}/{item['id']}")
    moved = (await agency.put(f"{API}/{item['id']}", json=listing(complement="Apto 99", title="Texto sem análise"))).json()
    hidden = (await saved(person))[0]
    assert (hidden["title"], hidden["home"]) == (item["title"], None)
    await review(admin, moved)
    assert (await saved(person))[0]["home"]["id"] == item["id"]
    await person.delete(f"{FAVORITES}/{item['id']}")
    assert await saved(person) == []


async def test_favorites_are_private_and_need_a_published_listing(client, make_agency, make_person, admin) -> None:
    agency = await make_agency()
    item = await publish(agency, admin)
    owner, stranger = await make_person(), await make_person()
    await owner.post(f"{FAVORITES}/{item['id']}")
    entry = (await saved(owner))[0]
    assert await saved(stranger) == []
    await stranger.delete(f"{FAVORITES}/entries/{entry['id']}")
    await stranger.delete(f"{FAVORITES}/{item['id']}")
    assert len(await saved(owner)) == 1
    assert (await client.get(FAVORITES)).status_code == 401
    pending = await create(agency, complement="Apto 77")
    assert (await owner.post(f"{FAVORITES}/{pending['id']}")).status_code == 404
