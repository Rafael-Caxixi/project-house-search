# Architecture

## Style
A stateless modular monolith. Routers handle HTTP concerns, services own business rules, repositories own persistence, and Pydantic schemas define explicit API contracts.

## Domains
Identity and access; companies and memberships; properties and media; discovery/search; favorites; administration and audit.

## Data
PostgreSQL is the system of record. Public resource identifiers use UUIDs. Prices use fixed-precision decimals in BRL. Search is paginated with a hard maximum page size. SQLAlchemy expressions bind user values.

## Tenant isolation
All company-owned operations must be scoped to authenticated company membership. PostgreSQL RLS is required before company features go live. The first property endpoint is an unauthenticated development slice and is not production-safe.

## Evolution
Start with indexed relational filters. Add full-text and geospatial search when requirements are validated. Store media in private S3-compatible storage and process uploads asynchronously. Evaluate SSR/prerendering before public launch for property-page SEO.
