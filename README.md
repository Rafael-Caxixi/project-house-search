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

Apply migrations:
```bash
docker compose exec api alembic upgrade head
```

Run backend tests:
```bash
docker compose exec api pytest
```

## Delivery status
The initial repository foundation and property-search slice are in place. Property moderation states and full-address fields are being introduced in this increment. Authentication, company registration workflows, tenant isolation/RLS, favorites persistence, media storage, administrator review endpoints and production security hardening remain subsequent implementation steps.

See [ARCHITECTURE.md](ARCHITECTURE.md) and [SECURITY.md](SECURITY.md).
