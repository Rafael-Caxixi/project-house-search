import pytest
from pydantic import ValidationError
from backend.app.modules.properties.schemas import PropertyCreate

def valid_property_payload() -> dict:
    return {
        "title": "Apartment near the park",
        "description": "A bright apartment with a balcony and two bedrooms.",
        "listing_type": "sale",
        "price_brl": "650000.00",
        "state": "sp",
        "city": "Sao Paulo",
        "neighborhood": "Pinheiros",
        "street": "Rua dos Pinheiros",
        "street_number": "450",
        "complement": "Unit 34",
        "postal_code": "05422-001",
        "original_listing_url": "https://agency.example/listings/123",
    }

def test_property_payload_normalizes_url_and_accepts_full_address_fields() -> None:
    payload = PropertyCreate.model_validate(valid_property_payload())
    assert payload.street_number == "450"
    assert payload.postal_code == "05422-001"

def test_property_payload_rejects_client_controlled_moderation_fields() -> None:
    values = valid_property_payload()
    values["moderation_status"] = "approved"
    with pytest.raises(ValidationError):
        PropertyCreate.model_validate(values)

def test_property_payload_rejects_unknown_fields() -> None:
    values = valid_property_payload()
    values["company_id"] = "attacker-controlled"
    with pytest.raises(ValidationError):
        PropertyCreate.model_validate(values)

def test_property_payload_requires_complete_public_address() -> None:
    values = valid_property_payload()
    values.pop("street_number")
    with pytest.raises(ValidationError):
        PropertyCreate.model_validate(values)
