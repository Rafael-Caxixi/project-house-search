import pytest
from pydantic import ValidationError
from backend.app.modules.auth.schemas import RegisterRequest
from backend.app.modules.auth.security import hash_password, verify_password

def test_company_registration_requires_company_name() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Agency Owner",
            email="owner@agency.example",
            password="a-very-long-test-password",
            account_type="company",
        )

def test_individual_registration_rejects_company_name() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Property Seeker",
            email="seeker@example.com",
            password="a-very-long-test-password",
            account_type="individual",
            company_name="Unexpected Agency",
        )

def test_password_hash_is_not_plaintext_and_can_be_verified() -> None:
    password = "a-very-long-test-password"
    password_hash = hash_password(password)
    assert password_hash != password
    assert password_hash.startswith("$argon2id$")
    assert verify_password(password_hash, password)
    assert not verify_password(password_hash, "wrong-password")
