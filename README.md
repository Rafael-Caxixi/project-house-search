# Morada

A Brazilian real-estate discovery platform connecting property seekers with real-estate companies.

## Product rules
- Visitors can search sale and rental listings without an account.
- Individual users can register and save favorites.
- Real-estate company registration is automatic; company workspaces are available after account creation.
- Property listings require administrative review before public publication.
- Public property pages display the complete address, as selected for the MVP.
- Brazilian market defaults: Portuguese-facing product, BRL currency, states, cities and neighborhoods.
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
- `GET /api/v1/properties/mine`: list the authenticated company's own listings.
- `GET /api/v1/properties/moderation/pending`: administrator moderation queue.
- `PATCH /api/v1/properties/{property_id}/moderation`: administrator approves or rejects a listing.
- `GET /api/v1/favorites`, `POST /api/v1/favorites/{property_id}`, `DELETE /api/v1/favorites/{property_id}`: persistent favorites for signed-in users.
- `GET /api/v1/favorites`, `POST /api/v1/favorites/{property_id}`, `DELETE /api/v1/favorites/{property_id}`: persistent favorites for signed-in users.

Company submissions must include street, street number and postal code; public listing responses show the complete address.

State-changing authenticated requests require the `morada_csrf` cookie value in the `X-CSRF-Token` header. Production deployments must set `SESSION_COOKIE_SECURE=true` and use HTTPS. Administrator access is provisioned through trusted operational access; public registration never grants administrator privileges. After applying migrations, run `python -m backend.scripts.create_admin` from the repository root to create the first administrator interactively.

Apply migrations:
```bash
docker compose exec api alembic upgrade head
```

Run backend tests:
```bash
docker compose exec api pytest
```

## Delivery status
The initial repository foundation, property search, account registration, automatic company onboarding, session authentication, company-scoped listing management and administrative listing moderation are implemented as an initial development slice. MFA, password recovery, email verification, tenant RLS, persistent favorites, media storage, rate limiting, audit events and production security hardening remain outstanding.

See [ARCHITECTURE.md](ARCHITECTURE.md) and [SECURITY.md](SECURITY.md).
