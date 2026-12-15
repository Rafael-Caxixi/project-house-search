# Morada Parte 2 (filtros, favoritos e painéis) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Completar a busca, os favoritos e o ciclo do anúncio: cadastrar, analisar, publicar, editar e excluir.

**Architecture:** A edição e a análise ficam no módulo `properties`; favoritos passam a guardar o imóvel (`home_key`), não só o anúncio. O frontend mantém a busca inteira no endereço da página.

**Tech Stack:** o mesmo da Parte 1, sem dependências novas.

**Spec:** [docs/superpowers/specs/2026-12-14-morada-vitrine-comparador-design.md](../specs/2026-12-14-morada-vitrine-comparador-design.md)

## Global Constraints

As da [Parte 1](2026-12-14-morada-parte-1-comparacao-e-inicio.md).

## Review Focus

- Imobiliária muda o anúncio enquanto o administrador o analisa: a aprovação é recusada e o administrador vê a versão nova (Task 1).
- Preço digitado como "1.250.000,00", "1250000" ou "R$ 4.300" vira o mesmo número esperado (Task 4).
- Favorito de anúncio excluído continua na lista como indisponível e pode ser removido (Task 2).
- Preço mínimo maior que o máximo: os valores são trocados, em vez de dar lista vazia (Task 3).
- Sessão expirada no meio do painel: mensagem clara, sem perder o formulário (Task 4).

### Task 1: Ciclo do anúncio

**Files:** Modify `properties/{router,repository,schemas,service}.py`, `backend/tests/conftest.py` · Create `backend/tests/test_listings_api.py`

**Interfaces:** Produces
- `GET /properties/mine?page&page_size` → `{items, total, page, page_size}`, cada item com `moderation_status`, `rejection_reason`, `clicks_30d`
- `GET /properties/mine/{id}`, `PUT /properties/{id}` (corpo igual ao cadastro), `DELETE /properties/{id}`
- `GET /properties/moderation/pending` → itens com `company_name`, `updated_at`, `keep_separate` e `matches[]`
- `PATCH /properties/{id}/moderation` com `{status, reviewed_version, rejection_reason?, keep_separate?}`

- [x] Testes: só preço, condomínio ou IPTU mantém publicado; outro dado volta para análise e recalcula a chave; editar recusado volta para análise; outra imobiliária recebe 404 em ler, editar e excluir; recusa sem motivo → 422; versão antiga → 409; "manter separado" tira do grupo; cliques de 30 dias; excluir preserva o clique da imobiliária.

### Task 2: Favoritos por imóvel

**Files:** Create `backend/migrations/versions/0006_favorites_by_home.py`, `backend/tests/test_favorites_api.py` · Modify `favorites/*`, `homes/*`

**Interfaces:** Produces `home_key` em `HomeSummary` e `HomeDetail`; `GET /favorites` → `[{id, title, home | null}]`; `POST` e `DELETE /favorites/{property_id}`; `DELETE /favorites/entries/{favorite_id}`

- [x] Testes: salvar duas ofertas do mesmo imóvel gera um favorito; remover por outra oferta remove; anúncio excluído fica como indisponível; um usuário não mexe no favorito de outro.

### Task 3: Resultados, favoritos e galeria

**Files:** Create `components/Filters.tsx`, `pages/FavoritesPage.tsx` · Modify `lib/searchParams.ts`, `components/SearchBar.tsx`, `pages/{ResultsPage,PropertyPage}.tsx`, `hooks/account.ts`

- [x] Testes: todos os filtros vão e voltam pela URL; mínimo e máximo invertidos são trocados.

### Task 4: Painéis

**Files:** Create `lib/listing.ts`, `components/{RequireAccount,ConfirmDialog}.tsx`, `pages/{AgencyPage,ListingFormPage,ModerationPage}.tsx` · Modify `App.tsx`, `Layout.tsx`, `AuthPage.tsx`, `seed_demo.py` (contas e anúncios em análise)

- [x] Testes: leitura de valores em reais; formulário envia os dados certos; links de fotos inválidos são apontados.

### Task 5: Revisão final

- [x] Fluxo completo no navegador: cadastrar → aprovar → encontrar → comparar → sair → ver clique.
- [x] 375, 768 e 1280 px, teclado, movimento reduzido, revisão de segurança das mudanças.
