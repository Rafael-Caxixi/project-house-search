# House Search

A Brazilian real-estate discovery platform for property listings from independent real-estate companies.

## Product scope
- Search properties for sale and rent without an account.
- Browse property details, photos, location and original agency listing.
- Company workspaces for managing listings.
- Registered users can save favorite properties.
- Administrative workspace for platform operations.
- Brazilian market defaults: Portuguese-facing product, BRL currency, states, cities and neighborhoods.

## Technology
- Frontend: React 19, TypeScript, Vite, Tailwind CSS, shadcn/ui-compatible primitives, TanStack Router/Query, React Hook Form and Zod.
- Backend: Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2 async, Alembic.
- Data and infrastructure: PostgreSQL 16+, Redis 7, Celery, S3-compatible object storage, Docker Compose and Nginx.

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

## Project status
This repository is being delivered incrementally. The initial foundation includes a property-search vertical slice and development infrastructure. Production authentication, MFA, tenant RLS policies, malware scanning, external object storage, payment processing and production deployment hardening must be configured and verified before launch.

See [ARCHITECTURE.md](ARCHITECTURE.md), [SECURITY.md](SECURITY.md), and [docs/adr/0001-modular-monolith.md](docs/adr/0001-modular-monolith.md).
