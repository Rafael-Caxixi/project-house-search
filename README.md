# Morada

A Brazilian real-estate discovery platform connecting property seekers with real-estate companies.

## Product rules
- Visitors can search sale and rental listings without an account.
- Individual users can register and save favorites.
- Real-estate company registration is automatic; company workspaces are available after account creation.
- Property listings require administrative review before public publication.
- Public property pages display the complete address, as selected for the MVP.
- Brazilian market defaults: Portuguese-facing product, BRL currency, states, cities and neighborhoods.
- Each home appears once. One agency: plain listing. Two or more: price comparison.
- Monetization is intentionally deferred until the business model is validated.

## Technology
- Frontend: React 19, TypeScript, Vite, TanStack Query.
- Backend: Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2 async, Alembic.
- Data and infrastructure: PostgreSQL 16+, Docker Compose.

## Quick start
Requirements: Docker and Docker Compose.

```bash
cp .env.example .env
docker compose up --build
```

- Frontend: http://localhost:5173
- API: http://localhost:8000
- API health: http://localhost:8000/health/live
- OpenAPI docs: http://localhost:8000/docs (development only)

## API flows available
- `POST /api/v1/auth/register`: creates an individual account or an active company account automatically.
- `POST /api/v1/auth/login`, `GET /api/v1/auth/me`, `POST /api/v1/auth/logout`: session-cookie authentication.
- `POST /api/v1/properties`: authenticated company listing submission; submissions enter moderation as pending and unpublished.
- `GET /api/v1/properties/mine`, `GET /api/v1/properties/mine/{property_id}`: the authenticated company's own listings, with status and clicks of the last 30 days.
- `PUT /api/v1/properties/{property_id}`, `DELETE /api/v1/properties/{property_id}`: the company edits or deletes its listing. Price, condo fee and IPTU go live at once; any other change returns to moderation.
- `GET /api/v1/properties/moderation/pending`: administrator moderation queue.
- `PATCH /api/v1/properties/{property_id}/moderation`: administrator approves or rejects a listing.
- `GET /api/v1/favorites`, `POST /api/v1/favorites/{property_id}`, `DELETE /api/v1/favorites/{property_id}`, `DELETE /api/v1/favorites/entries/{favorite_id}`: favorites by home for signed-in users.
- `GET /api/v1/homes`: public search. Listings of the same home are one result, with the lowest price and the number of agencies.
- `GET /api/v1/homes/{property_id}`: one home with every offer, cheapest first.
- `GET /api/v1/places`: city and neighborhood suggestions.
- `GET /api/v1/properties/{property_id}/visit`: counts the click and redirects to the agency's listing.

Company submissions must include street, street number and postal code; public listing responses show the complete address.

State-changing authenticated requests require the `morada_csrf` cookie value in the `X-CSRF-Token` header. Production deployments must set `SESSION_COOKIE_SECURE=true` and use HTTPS. Administrator access is provisioned through trusted operational access; public registration never grants administrator privileges. After applying migrations, run `python -m backend.scripts.create_admin` from the repository root to create the first administrator interactively.

Apply migrations:
```bash
docker compose exec api alembic upgrade head
```

Fill a development database with fictional agencies and homes:
```bash
docker compose exec api python -m backend.scripts.seed_demo
```
It also creates one person, one agency and one administrator. Their e-mails and shared password are constants in `backend/scripts/seed_demo.py`. The script refuses to run unless `APP_ENV=development`; never run it against a public site.

Run backend tests. Database tests are skipped unless `TEST_DATABASE_URL` points to a PostgreSQL database whose name ends in `_test`; they erase its data.
```bash
pip install '.[dev]'
TEST_DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/house_search_test pytest
```

Run frontend tests:
```bash
cd frontend && npm test
```

## Delivery status
The initial repository foundation, property search, account registration, automatic company onboarding, session authentication, company-scoped listing management and administrative listing moderation are implemented as an initial development slice. MFA, password recovery, email verification, tenant RLS, media storage, rate limiting, audit events and production security hardening remain outstanding.

See [ARCHITECTURE.md](ARCHITECTURE.md) and [SECURITY.md](SECURITY.md).
