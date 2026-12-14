# Development Status

Last updated: 2026-12-13

## Confirmed product rules
- Product name: Morada.
- Market: Brazil, BRL, Brazilian states, cities and neighborhoods.
- Listings: sale and rent.
- Visitors can search without registration.
- Individual users can register and save favorites.
- Real-estate company accounts are created automatically at registration.
- Company listings require administrative review before publication.
- Complete property address is shown publicly.
- Monetization is deferred.

## Implemented development slice
- React/Vite landing and search interface.
- Individual and company registration UI.
- Argon2id password hashing.
- Opaque server-side sessions stored as SHA-256 token hashes.
- HttpOnly session cookie and double-submit CSRF token for state-changing authenticated routes.
- Automatic company and owner-membership creation.
- Company-scoped property submission and listing retrieval.
- Pending/unpublished default for all new property submissions.
- Administrator pending queue and approve/reject endpoint.
- Persistent user favorites.
- PostgreSQL migrations through revision 0004.
- GitHub Actions workflow for backend lint/tests and frontend typecheck/build.

## Local development
1. Copy `.env.example` to `.env`.
2. Start services with `docker compose up --build`.
3. Apply schema with `docker compose exec api alembic upgrade head`.
4. Create the first administrator from the repository root with `python -m backend.scripts.create_admin`.
5. Open the frontend at `http://localhost:5173`.

## API routes
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `POST /api/v1/auth/logout`
- `GET /api/v1/properties`
- `POST /api/v1/properties`
- `GET /api/v1/properties/mine`
- `GET /api/v1/properties/moderation/pending`
- `PATCH /api/v1/properties/{property_id}/moderation`
- `GET /api/v1/favorites`
- `POST /api/v1/favorites/{property_id}`
- `DELETE /api/v1/favorites/{property_id}`

## Not production-ready yet
- MFA/TOTP and account recovery.
- Email verification and company identity verification.
- PostgreSQL RLS policies and multi-tenant integration tests.
- Rate limiting, bot protection and login abuse controls.
- Audit trail for administrator and company actions.
- Private S3/MinIO image storage, upload validation and malware scanning.
- Full admin/company dashboard UI and property editing/deletion.
- LGPD workflows, security headers, reverse proxy/WAF, backups and deployment runbooks.
- End-to-end and load testing.

The GitHub Actions workflow is the source of truth for automated checks. Do not treat a feature as production-ready until its security controls, tests and operational setup are complete.
