# ADR 0001: Start with a modular monolith

- Status: Accepted
- Date: 2026-12-13

## Context
The MVP has closely related listing, search, favorites, company and administration domains.

## Decision
Use a stateless FastAPI modular monolith with router/service/repository boundaries and a separately deployable React frontend.

## Consequences
This keeps deployment and local development simple while preserving domain boundaries for possible future extraction. It avoids premature distributed-system complexity.
