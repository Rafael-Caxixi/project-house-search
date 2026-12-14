# Development Status

Last updated: 2026-12-14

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
- Portuguese interface: first page, results with filters and sorting kept in the address, home page with offers, favorites, sign-in and registration.
- Agency workspace: own listings with status, rejection reason and clicks of the last 30 days; create, edit and delete.
- Administrator queue: full listing data, offers it will be grouped with, option to keep it separate, approval, and rejection with a reason.
- Price, condo fee and IPTU changes go live at once. Any other change returns the listing to review.
- A listing changed while under review cannot be approved by mistake (`reviewed_version`).
- Grouping of listings for the same home by normalized address (`properties/matching.py`).
- Click counting on the way to the agency, without visitor data. An indicator, not a billing source.
- Fictional development data (`backend/scripts/seed_demo.py`).
- Individual and company registration UI.
- Argon2id password hashing.
- Opaque server-side sessions stored as SHA-256 token hashes.
- HttpOnly session cookie and double-submit CSRF token for state-changing authenticated routes.
- Automatic company and owner-membership creation.
- Company-scoped property submission and listing retrieval.
- Pending/unpublished default for all new property submissions.
- Administrator pending queue and approve/reject endpoint.
- Favorites by home: saved once whichever offer was chosen, kept as unavailable when the home goes offline.
- PostgreSQL migrations through revision 0006.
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
- `GET /api/v1/homes`
- `GET /api/v1/homes/{property_id}`
- `GET /api/v1/places`
- `GET /api/v1/properties/{property_id}/visit`
- `POST /api/v1/properties`
- `GET /api/v1/properties/mine`
- `GET /api/v1/properties/mine/{property_id}`
- `PUT /api/v1/properties/{property_id}`
- `DELETE /api/v1/properties/{property_id}`
- `GET /api/v1/properties/moderation/pending`
- `PATCH /api/v1/properties/{property_id}/moderation`
- `GET /api/v1/favorites`
- `POST /api/v1/favorites/{property_id}`
- `DELETE /api/v1/favorites/{property_id}`
- `DELETE /api/v1/favorites/entries/{favorite_id}`

## Assets
`frontend/public/img/inicio-*.webp`: Unsplash photo 1706164971302-e30c0640cc3b, Unsplash License.

## Not production-ready yet
- MFA/TOTP and account recovery.
- Email verification and company identity verification.
- PostgreSQL RLS policies. Company isolation is enforced and tested in the API.
- Rate limiting, bot protection and login abuse controls.
- Audit trail for administrator and company actions.
- Private S3/MinIO image storage, upload validation and malware scanning.
- LGPD workflows, security headers, reverse proxy/WAF, backups and deployment runbooks.
- End-to-end and load testing.

The GitHub Actions workflow is the source of truth for automated checks. Do not treat a feature as production-ready until its security controls, tests and operational setup are complete.
