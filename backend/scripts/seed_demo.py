"""Fills a development database with fictional agencies and homes.

Every agency, address unit and price here is invented. Links use the reserved .example domain.
"""
import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.config import settings
from backend.app.core.database import SessionFactory, engine
from backend.app.modules.auth.models import Company, CompanyMembership, User
from backend.app.modules.auth.security import hash_password
from backend.app.modules.properties.matching import build_match_key
from backend.app.modules.properties.models import ModerationStatus, Property

NAMESPACE = uuid.UUID("6f0c2f0e-5d0b-4c53-9a55-0d8f3a6f1c11")
AGENCIES = ("Horizonte Imóveis", "Casa Aroeira", "Ponte Nova Imobiliária", "Viga Consultoria Imobiliária")
# Public on purpose: these accounts exist only in development databases.
DEMO_PASSWORD = "morada-demo-2026"
ADMIN_EMAIL = "admin@example.com"
PERSON_EMAIL = "pessoa@example.com"
AGENCY_EMAIL = "imobiliaria@example.com"  # Belongs to the first agency.
PHOTOS = {
    "sala_madeira": "1600607687939-ce8a6c25118c", "sala_escada": "1600566753086-00f18fb6b3ea",
    "sala_sol": "1600210492486-724fe5c67fb0", "sala_clara": "1560448204-e02f11c3d0e2",
    "estudio": "1522708323590-d24dbb6b0267", "sala_plantas": "1502672260266-1c1ef2d93688",
    "sala_tacos": "1493809842364-78817add7ffb", "casa_piscina": "1512917774080-9991f1c4c750",
    "casa_varanda": "1564013799919-ab600027ffc6", "jantar": "1560185007-cde436f6a4d0",
    "cozinha": "1484154218962-a197022b5858", "bancada": "1556912173-46c336c7fd55",
    "poltrona": "1586023492125-27b2c045efd7", "casa_noite": "1600585154340-be6161a56a0c",
    "casa_branca": "1600596542815-ffad4c1539a9", "casa_moderna": "1613490493576-7fde63acd811",
    "escritorio": "1497366216548-37526070297c",
}

# listing, type, title, (neighborhood, city, state, postal code, street, number, complement),
# (bedrooms, bathrooms, parking, area), photos, [(agency, price, condo fee, yearly IPTU)]
HOMES = (
    ("sale", "house", "Casa térrea com piscina e jardim", ("Alto de Pinheiros", "São Paulo", "SP", "05444-000", "Rua dos Macunis", "85", None), (4, 4, 4, 310), ("casa_branca", "sala_madeira", "cozinha"), [(0, 3150000, None, 14200), (1, 2980000, None, 14200), (3, 3240000, None, None)]),
    ("sale", "apartment", "Apartamento com varanda perto do metrô", ("Vila Mariana", "São Paulo", "SP", "04010-100", "Rua Domingos de Morais", "1234", "Apto 82"), (2, 2, 1, 78), ("sala_sol", "bancada", "jantar"), [(0, 705000, 920, 2100), (1, 685000, 920, 2100), (2, 719000, None, 2100), (3, 698000, 920, None)]),
    ("sale", "apartment", "Apartamento reformado com cozinha aberta", ("Pinheiros", "São Paulo", "SP", "05422-001", "Rua dos Pinheiros", "450", "Apto 34"), (2, 1, 1, 64), ("cozinha", "sala_tacos"), [(2, 620000, 780, 1650), (0, 598000, 780, 1650)]),
    ("sale", "house", "Sobrado de madeira e vidro", ("Lagoa da Conceição", "Florianópolis", "SC", "88062-000", "Rua das Rendeiras", "210", None), (3, 3, 2, 205), ("casa_noite", "sala_escada", "jantar"), [(1, 1890000, None, 5200), (3, 1945000, None, 5200)]),
    ("sale", "apartment", "Apartamento claro com vista aberta", ("Boa Viagem", "Recife", "PE", "51020-000", "Avenida Conselheiro Aguiar", "2205", "Apto 1501"), (3, 3, 2, 112), ("sala_clara", "bancada"), [(2, 845000, 1150, 3300)]),
    ("sale", "house", "Casa de esquina com varanda e piscina", ("Jardim Guanabara", "Campinas", "SP", "13073-000", "Rua Barão de Itapura", "1890", None), (4, 3, 3, 260), ("casa_varanda", "jantar"), [(1, 1420000, None, 6100)]),
    ("sale", "house", "Casa moderna em dois pavimentos", ("Alphaville", "Barueri", "SP", "06454-000", "Alameda Grajaú", "77", "Casa 12"), (5, 6, 4, 420), ("casa_moderna", "sala_madeira"), [(0, 4650000, 1900, 21000), (3, 4490000, 1900, 21000)]),
    ("sale", "studio", "Estúdio mobiliado no centro", ("Savassi", "Belo Horizonte", "MG", "30112-000", "Rua Pernambuco", "1002", "Unidade 707"), (1, 1, 1, 36), ("estudio", "poltrona"), [(3, 365000, 510, 980)]),
    ("rent", "apartment", "Apartamento silencioso com plantas e sol", ("Vila Madalena", "São Paulo", "SP", "05435-000", "Rua Harmonia", "512", "Apto 21"), (2, 1, 1, 70), ("sala_plantas", "cozinha"), [(0, 4300, 850, 1900), (1, 4150, 850, 1900), (2, 4390, None, None)]),
    ("rent", "studio", "Estúdio pronto para morar", ("Consolação", "São Paulo", "SP", "01302-000", "Rua da Consolação", "2100", "Apto 1204"), (1, 1, 0, 32), ("poltrona", "estudio"), [(2, 2600, 480, 720), (3, 2550, 480, 720)]),
    ("rent", "apartment", "Apartamento com piso de tacos", ("Higienópolis", "São Paulo", "SP", "01238-000", "Rua Sergipe", "340", "Apto 61"), (3, 2, 1, 118), ("sala_tacos", "jantar"), [(1, 7800, 1650, 5400)]),
    ("rent", "house", "Casa com quintal e piscina", ("Pampulha", "Belo Horizonte", "MG", "31270-000", "Rua Expedicionário Alício", "455", None), (3, 3, 2, 190), ("casa_piscina", "sala_clara"), [(0, 6200, None, 3100)]),
    ("rent", "commercial", "Andar corporativo com recepção", ("Funcionários", "Belo Horizonte", "MG", "30130-000", "Avenida Afonso Pena", "3200", "Sala 901"), (0, 2, 4, 240), ("escritorio",), [(3, 14500, 3800, 12000)]),
)

# Same shape as HOMES. The first one is another offer of a published home.
WAITING = (
    ("sale", "apartment", "Apartamento em Pinheiros com cozinha integrada", ("Pinheiros", "São Paulo", "SP", "05422-001", "Rua dos Pinheiros", "450", "Apartamento 34"), (2, 1, 1, 65), ("cozinha", "sala_sol"), [(3, 609000, 780, 1650)]),
    ("rent", "house", "Casa com quintal perto do parque", ("Ipiranga", "São Paulo", "SP", "04263-000", "Rua Bom Pastor", "901", None), (3, 2, 2, 150), ("casa_varanda", "sala_clara"), [(0, 5400, None, 2800)]),
)
REFUSED = (
    ("sale", "land", "Terreno plano em rua asfaltada", ("Cambuí", "Campinas", "SP", "13024-000", "Rua Coronel Quirino", "1500", None), (0, 0, 0, 360), ("casa_varanda",), [(0, 890000, None, 2400)]),
)


def require_development(app_env: str) -> None:
    if app_env != "development":
        raise SystemExit("Demo data can only be created when APP_ENV=development.")


def photo_url(name: str) -> str:
    return f"https://images.unsplash.com/photo-{PHOTOS[name]}?auto=format&fit=crop&w=1200&q=75"


async def seed(session: AsyncSession) -> int:
    """Creates whatever is missing and returns how many listings were added."""
    for name in AGENCIES:
        agency_id = uuid.uuid5(NAMESPACE, name)
        if await session.get(Company, agency_id) is None:
            session.add(Company(id=agency_id, name=name))
    await session.flush()
    await add_accounts(session)

    added = (
        await add_listings(session, HOMES, ModerationStatus.APPROVED)
        + await add_listings(session, WAITING, ModerationStatus.PENDING)
        + await add_listings(session, REFUSED, ModerationStatus.REJECTED, "A foto mostra uma casa, não o terreno anunciado.")
    )
    await session.commit()
    return added


async def add_accounts(session: AsyncSession) -> None:
    agency_id = uuid.uuid5(NAMESPACE, AGENCIES[0])
    for email, name, extra in (
        (ADMIN_EMAIL, "Administração Demo", {"is_admin": True}),
        (PERSON_EMAIL, "Pessoa Demo", {}),
        (AGENCY_EMAIL, "Imobiliária Demo", {"account_type": "company", "company_id": agency_id}),
    ):
        if await session.scalar(select(User.id).where(User.email == email)) is not None:
            continue
        user = User(id=uuid.uuid5(NAMESPACE, email), email=email, full_name=name, password_hash=hash_password(DEMO_PASSWORD), **extra)
        session.add(user)
        await session.flush()
        if user.company_id:
            session.add(CompanyMembership(company_id=user.company_id, user_id=user.id))


async def add_listings(session: AsyncSession, homes: tuple, status: ModerationStatus, rejection_reason: str | None = None) -> int:
    added = 0
    for listing_type, property_type, title, address, size, photos, offers in homes:
        neighborhood, city, state, postal_code, street, street_number, complement = address
        bedrooms, bathrooms, parking_spaces, area_sqm = size
        urls = [photo_url(name) for name in photos]
        for agency, price, condo_fee, iptu in offers:
            listing_id = uuid.uuid5(NAMESPACE, f"{title}/{AGENCIES[agency]}")
            if await session.get(Property, listing_id) is not None:
                continue
            session.add(Property(
                id=listing_id, company_id=uuid.uuid5(NAMESPACE, AGENCIES[agency]), title=title,
                description=(
                    f"{title} em {neighborhood}, {city}. Ambientes bem iluminados, boa ventilação e "
                    "comércio próximo. Anúncio fictício, criado apenas para desenvolvimento."
                ),
                listing_type=listing_type, property_type=property_type, price_brl=price,
                state=state, city=city, neighborhood=neighborhood, street=street,
                street_number=street_number, complement=complement, postal_code=postal_code,
                bedrooms=bedrooms, bathrooms=bathrooms, parking_spaces=parking_spaces, area_sqm=area_sqm,
                original_listing_url=f"https://imobiliaria-{agency + 1}.example/imovel/{listing_id}",
                image_url=urls[0], image_urls=urls, condo_fee_brl=condo_fee, iptu_yearly_brl=iptu,
                match_key=build_match_key(
                    listing_type=listing_type, property_type=property_type, postal_code=postal_code,
                    street_number=street_number, complement=complement,
                ),
                moderation_status=status, is_published=status == ModerationStatus.APPROVED,
                rejection_reason=rejection_reason,
            ))
            added += 1
    return added


async def run() -> None:
    require_development(settings.app_env)
    try:
        async with SessionFactory() as session:
            print(f"{await seed(session)} demo listings created.")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(run())
