# Security baseline

## Implemented in the initial slice
- Environment-based configuration and no real secrets in source.
- Pydantic input schema rejects unknown fields and bounds important values.
- SQLAlchemy parameter binding and explicit response schema.
- Bounded pagination and explicit CORS origins.
- Public property search returns only records marked both published and administratively approved.
- New property submissions default to pending moderation and unpublished.
- Company write endpoints remain disabled until authentication and tenant authorization are available.

## Required before production
- Server-side sessions, Argon2id, secure HttpOnly cookies, CSRF protection and administrator MFA.
- RBAC and tenant ownership checks on every company route; PostgreSQL RLS with cross-tenant tests.
- TLS, hardened Nginx headers, WAF, Redis rate limits and bot protection.
- Private media storage, file signature/size validation and malware scanning.
- Secret manager, encrypted backups, LGPD retention/erasure workflows.
- CI secret/dependency/SAST/container scans, SBOM and DAST.

## Disclosure
Report suspected vulnerabilities privately to repository maintainers. Never include credentials or personal data in public issues.
