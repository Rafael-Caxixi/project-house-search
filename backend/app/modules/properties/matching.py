"""Decides when two listings describe the same home.

Grouping different homes misleads the visitor more than showing a duplicate, so every
doubtful address yields no key and the listing stands alone.
"""
import re
import unicodedata

# Types that share a street number with other units, so the unit must be known.
UNIT_REQUIRED = {"apartment", "studio", "commercial"}
NOISE = {"apto", "apt", "ap", "apartamento", "unidade", "unid", "un", "casa", "n", "no", "nro", "numero"}
BUILDINGS = {"bloco": "bloco", "bl": "bloco", "blc": "bloco", "torre": "torre", "tr": "torre"}

MAX_KEY_LENGTH = 255  # size of properties.match_key


def _tokens(value: str | None) -> list[str]:
    decomposed = unicodedata.normalize("NFKD", value or "")
    plain = "".join(char for char in decomposed if not unicodedata.combining(char)).lower()
    return [
        (token.lstrip("0") or "0") if token.isdigit() else token
        for token in re.findall(r"[a-z]+|[0-9]+", plain)
    ]


def _normalize_complement(value: str | None) -> str:
    tokens = [token for token in _tokens(value) if token not in NOISE]
    buildings: list[str] = []
    units: list[str] = []
    index = 0
    while index < len(tokens):
        building = BUILDINGS.get(tokens[index])
        if building and index + 1 < len(tokens):
            buildings.append(f"{building}:{tokens[index + 1]}")
            index += 2
        else:
            units.append(tokens[index])
            index += 1
    return " ".join(sorted(buildings) + units)


def _has_unit(normalized: str) -> bool:
    return any(":" not in part for part in normalized.split())


def build_match_key(
    *,
    listing_type: str,
    property_type: str,
    postal_code: str | None,
    street_number: str | None,
    complement: str | None,
) -> str | None:
    digits = re.sub(r"\D", "", postal_code or "")
    number = " ".join(_tokens(street_number))
    if len(digits) != 8 or not re.search(r"[1-9]", number):
        return None
    unit = _normalize_complement(complement)
    if property_type in UNIT_REQUIRED and not _has_unit(unit):
        return None
    key = "|".join((listing_type, property_type, digits, number, unit))
    return key if len(key) <= MAX_KEY_LENGTH else None
