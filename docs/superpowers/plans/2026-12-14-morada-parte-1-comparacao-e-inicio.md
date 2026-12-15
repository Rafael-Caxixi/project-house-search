# Morada Parte 1 (comparação e tela inicial) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Agrupar anúncios do mesmo imóvel, expor busca/detalhe/cliques e entregar a nova tela inicial para aprovação visual.

**Architecture:** Cada anúncio guarda uma `match_key` calculada do endereço. Consultas públicas particionam por `coalesce(match_key, id)`. O frontend consome só imóveis agrupados (`/homes`).

**Tech Stack:** FastAPI, SQLAlchemy 2 async, PostgreSQL 16, Alembic; React 19, Vite, TanStack Query, react-router, Vitest.

**Spec:** [docs/superpowers/specs/2026-12-14-morada-vitrine-comparador-design.md](../specs/2026-12-14-morada-vitrine-comparador-design.md)

A Parte 2 (filtros completos, favoritos, painéis e revisão final) ganha plano próprio depois da aprovação visual.

## Global Constraints

- Texto visível em português; código e API em inglês.
- Cores: fundo `#F5F6F7`, superfície `#FFFFFF`, texto `#17212E`, ação `#16324F`, menor preço `#B9472A` (e só nele).
- Letra Onest servida localmente; números tabulares em preços.
- Nada do Trivago (nome, logo, cores, textos) nem modelos pagos da ProfitizeBuild.
- Funciona de 375 px a telas largas, por teclado, e respeita `prefers-reduced-motion`.
- Nenhum imóvel fictício aparece fora do banco de desenvolvimento.
- Commits só quando o dono do projeto pedir.

## Review Focus

- Busca com `%` ou `_`: tratados como texto, não como curinga (Task 3).
- "apto 82 bloco B" e "Bloco B, ap. 082" são a mesma unidade; "bloco 2 apto 3" e "bloco 3 apto 2" não (Task 2).
- Anúncio antigo sem CEP, número ou imobiliária: aparece sozinho e não derruba a busca (Task 3).
- Página além da última: lista vazia com o total correto (Task 3).
- Foto quebrada ou ausente: espaço neutro, sem ícone de imagem quebrada (Task 5).

### Task 1: Banco que nasce do zero

**Files:** Modify `backend/migrations/versions/0001_create_properties.py`, `.github/workflows/ci.yml` · Create `backend/tests/conftest.py`, `backend/tests/test_migrations.py`

**Interfaces:** Produces fixtures `session: AsyncSession` e `client: httpx.AsyncClient`, sobre o banco de `TEST_DATABASE_URL` (ausente = testes pulados; a CI sempre define).

- [ ] Teste `test_upgrade_downgrade_upgrade_on_empty_database`: `upgrade head`, `downgrade base`, `upgrade head` terminam com código 0.
- [ ] Rodar contra PostgreSQL 16. Esperado: falha com `type "listing_type" already exists`.
- [ ] Usar `postgresql.ENUM(..., create_type=False)` com criação explícita única.
- [ ] Rodar de novo. Esperado: passa.
- [ ] Adicionar serviço `postgres:16-alpine` e `TEST_DATABASE_URL` à CI.

### Task 2: Chave do mesmo imóvel

**Files:** Create `backend/app/modules/properties/matching.py`, `backend/tests/test_matching.py`, `backend/migrations/versions/0005_home_matching_and_clicks.py` · Modify `models.py`, `schemas.py`, `service.py`

**Interfaces:** Produces
- `build_match_key(*, listing_type: str, property_type: str, postal_code: str | None, street_number: str | None, complement: str | None) -> str | None`
- Colunas em `Property`: `match_key`, `keep_separate`, `rejection_reason`, `condo_fee_brl`, `iptu_yearly_brl`, `image_urls` (JSONB)
- Modelo `PropertyClick(id, property_id SET NULL, company_id CASCADE, created_at)`

- [ ] Testes: variações iguais ("Apto 82", "apartamento 82", "ap. 082"); bloco em qualquer ordem; blocos trocados diferem; apartamento, estúdio e comercial sem complemento → `None`; "s/n", CEP ausente → `None`; casa sem complemento agrupa; venda e aluguel diferem.
- [ ] Implementar; rodar `pytest backend/tests/test_matching.py`.
- [ ] Migração com extensão `unaccent`, colunas, tabela e preenchimento dos anúncios existentes.

### Task 3: Busca, detalhe, locais e cliques

**Files:** Create `backend/app/modules/homes/{__init__,schemas,repository,router}.py`, `backend/tests/test_homes_api.py` · Modify `main.py`, `properties/router.py`, `properties/repository.py` (remove a busca pública antiga)

**Interfaces:** Produces
- `GET /api/v1/homes?listing_type&q&city&state&neighborhood&property_type&min_price&max_price&bedrooms&bathrooms&parking_spaces&min_area&max_area&min_companies&sort&page&page_size` → `{items, total, page, page_size}`; `sort` ∈ `recent|price_asc|price_desc|area_desc`
- `GET /api/v1/homes/{property_id}` → detalhe com `offers[]`, da mais barata para a mais cara
- `GET /api/v1/places?q&listing_type` → `[{city, state, neighborhood, homes}]`
- `GET /api/v1/properties/{property_id}/visit` → 302

- [ ] Testes: três imobiliárias → um item, `min_price` certo, `company_count == 3`; mesma imobiliária duas vezes conta uma; filtro usa qualquer oferta; "Sao Paulo" acha "São Paulo"; `%` não é curinga; pendente nunca aparece; total por imóvel e página além do fim; anúncio legado.
- [ ] Testes de visita: redireciona para o link salvo; segundo clique em 30 min não conta; robô não conta; não publicado → 404.
- [ ] Implementar; `pytest` e `ruff check backend` passam.

### Task 4: Dados fictícios

**Files:** Create `backend/scripts/seed_demo.py`, `backend/tests/test_seed_demo.py`

- [ ] Teste: recusa quando `app_env != "development"`; rodar duas vezes não duplica.
- [ ] Quatro imobiliárias fictícias, com links em domínio `.example`, e imóveis de venda e aluguel, parte com 2 a 4 ofertas.

### Task 5: Identidade e tela inicial

**Files:** Create em `frontend/src/`: `lib/{api,format,searchParams}.ts`, `components/{Header,Footer,SearchBar,HomeCard,Photo}.tsx`, `pages/{HomePage,ResultsPage,PropertyPage,AuthPage}.tsx`, `styles/*.css`, testes Vitest · Replace `App.tsx`, `styles.css`

**Interfaces:** Consumes as rotas da Task 3. Rotas: `/`, `/buscar`, `/imovel/:id`, `/entrar`, `/criar-conta`. Resultados e imóvel saem em versão funcional simples; os filtros completos ficam na Parte 2.

- [ ] Testes: cartão com uma oferta não diz "a partir de" nem "Comparar"; com três diz "A partir de", "3 imobiliárias anunciam" e "Comparar ofertas"; foto com erro vira espaço neutro; filtros vão e voltam pela URL.
- [ ] Construir, com abertura em camadas e busca utilizável desde o primeiro instante.
- [ ] `npm test`, `npm run typecheck`, `npm run build` passam.
- [ ] Conferir no navegador em 375, 768 e 1280 px, teclado e movimento reduzido. **Parar para aprovação visual.**
