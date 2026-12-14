# Architecture

## Style
A stateless modular monolith. Routers handle HTTP concerns, services own business rules, repositories own persistence, and Pydantic schemas define explicit API contracts.

## Domains
Identity and access; companies and memberships; properties and media; discovery/search; favorites; administration and audit.

## Product decisions
Company self-registration is automatic. Property submissions enter the pending moderation state and are not public until an administrator approves them. Public property responses include the complete address, including street number, complement and postal code when provided.

## Data
PostgreSQL is the system of record. Public resource identifiers use UUIDs. Prices use fixed-precision decimals in BRL. Search is paginated with a hard maximum page size. SQLAlchemy expressions bind user values.

## Grouping homes
Each listing stores a `match_key` built from purpose, type, postal code, number and unit. Listings sharing a key are offers for one home; a doubtful address has no key and stands alone. Public search, totals and pagination count homes, not listings.

## Tenant isolation
All company-owned operations must be scoped to authenticated company membership. PostgreSQL RLS is required before company features go live. Company write endpoints remain disabled until authentication, authorization and tenant scoping are implemented.

## Evolution
Start with indexed relational filters. Add full-text and geospatial search when requirements are validated. Store media in private S3-compatible storage and process uploads asynchronously. Evaluate SSR/prerendering before public launch for property-page SEO.
