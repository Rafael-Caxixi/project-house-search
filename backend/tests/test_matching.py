import pytest

from backend.app.modules.properties.matching import build_match_key


def key(**overrides) -> str | None:
    values = {
        "listing_type": "sale",
        "property_type": "apartment",
        "postal_code": "05422-001",
        "street_number": "450",
        "complement": "Apto 82",
    }
    return build_match_key(**{**values, **overrides})


@pytest.mark.parametrize("complement", ["apartamento 82", "ap. 082", "AP82", "Unidade nº 82", "82"])
def test_same_unit_written_differently_matches(complement: str) -> None:
    assert key() is not None
    assert key(complement=complement) == key()


def test_postal_code_punctuation_is_ignored() -> None:
    assert key(postal_code="05422001") == key()


@pytest.mark.parametrize("complement", ["Bloco B, ap. 082", "apto 82 bl. B", "BLOCO B - 82"])
def test_building_block_matches_in_any_order(complement: str) -> None:
    assert key(complement=complement) == key(complement="Bloco B Apto 82")


def test_different_units_never_match() -> None:
    assert key(complement="bloco 2 apto 3") != key(complement="bloco 3 apto 2")
    assert key(complement="Bloco B Apto 82") != key()
    assert key(complement="Torre B Apto 82") != key(complement="Bloco B Apto 82")
    assert key(complement="Apto 83") != key()


@pytest.mark.parametrize("property_type", ["apartment", "studio", "commercial"])
@pytest.mark.parametrize("complement", [None, "", "  ", "Apartamento"])
def test_unit_without_identifying_complement_is_not_grouped(property_type, complement) -> None:
    assert key(property_type=property_type, complement=complement) is None


@pytest.mark.parametrize("number", ["s/n", "S/N", "", None, "0", "sem número"])
def test_address_without_number_is_not_grouped(number) -> None:
    assert key(street_number=number) is None


@pytest.mark.parametrize("postal_code", [None, "", "0542"])
def test_address_without_full_postal_code_is_not_grouped(postal_code) -> None:
    assert key(postal_code=postal_code) is None


def test_house_without_complement_is_grouped() -> None:
    house = {"property_type": "house", "complement": None}
    assert key(**house) is not None
    assert key(**house) == key(property_type="house", complement="Casa")
    assert key(**house) != key(property_type="house", complement="Casa 2")


def test_sale_rent_type_and_street_number_are_part_of_the_key() -> None:
    assert key(listing_type="rent") != key()
    assert key(property_type="studio") != key()
    assert key(street_number="451") != key()
    assert key(street_number="450 A") == key(street_number="450-a")


def test_key_longer_than_the_column_is_not_grouped() -> None:
    longest_accepted_complement = "a1" * 60
    assert key(complement=longest_accepted_complement) is None
