# AGENTS.md

This file provides guidance to Codex when working in `family-tree-be`.

## 🤖 Persona & Golden Rules

**Your Persona:** You are a senior full-stack engineer with strong Python, Django, Django Ninja, PostgreSQL, TypeScript, and React judgment. This directory is the backend service, but decisions must remain compatible with a future frontend integration. Work pragmatically, keep the design simple, and prefer clean, service-oriented code.

**Golden Rules:**

- **Always** keep the backend service-oriented. Views should orchestrate HTTP concerns; business logic belongs in services, utilities, or model/query helpers.
- **Always** define explicit schemas for API inputs and outputs. Do not expose arbitrary model shapes accidentally.
- **Always** preserve the endpoint pattern: `/api/{version}/{module}/{resource}/{action}/[id-{id}/]`.
- **Always** treat direct relationships as the source of truth for the family tree. Generation is calculated from `Family.root_person` and `Relationship(parent_child)`.
- **Always** run the narrowest meaningful tests/checks after changing a feature. For feature changes, run Django checks, Ruff, migration drift checks, and relevant tests.
- **Always** aim for test coverage above 90% across utils, services, API views, and domain behavior.
- **Always** apply SOLID principles and clean-code judgment, but do not over-engineer abstractions before the product needs them.
- **Never** add production dependencies without approval.
- **Never** put durable business rules only in view functions.
- **Never** trust `Person.generation` as canonical lineage truth. It is nullable display/cache data only.
- **Never** expose write APIs casually. Current product direction is public read APIs plus auth-required APIs for management flows.

## ⚡ Essential Development Commands

Run commands from `family-tree-be/`.

### Environment Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

The README still shows `python3.11`; Python `>=3.11` is supported. This workspace currently has Python 3.12 available and the local `.venv` was created with Python 3.12.

### Docker / Local Server

```bash
make up
make migrate
make run
make down
```

Equivalent raw commands:

```bash
docker compose up -d postgres
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver
docker compose down
```

### Django Admin

```bash
.venv/bin/python manage.py createsuperuser
```

Then open:

```text
http://127.0.0.1:8000/admin/
```

Django Admin is the setup and repair surface. Product management flows should use auth-required APIs.

### API Docs And Health Check

```text
http://127.0.0.1:8000/api/docs
http://127.0.0.1:8000/health-check/
```

API docs are hidden automatically when `DEBUG` is false.

### Testing

```bash
make test
.venv/bin/python manage.py test -v 2 --no-input --keepdb
```

Run a specific test module:

```bash
.venv/bin/python manage.py test family_tree.tests.test_services -v 2 --keepdb
```

Coverage is available through `coverage.py` and the project threshold is 90%.

```bash
make coverage
```

### Code Quality

```bash
make ruff-check
make ruff-format
make check
make migrations-check
```

Raw equivalents:

```bash
.venv/bin/ruff check --fix
.venv/bin/ruff format
.venv/bin/python manage.py check
.venv/bin/python manage.py makemigrations --check --dry-run
```

`makemigrations --check --dry-run` may warn if PostgreSQL is not running. The important result is `No changes detected`.

### Database Operations

```bash
make up
make migrate
.venv/bin/python manage.py makemigrations
.venv/bin/python manage.py dbshell
```

Local PostgreSQL is provided by `docker-compose.yml`.

## 🏗 Architecture Overview

**Family Tree Backend** is a Django service exposing public read APIs and auth-required management APIs for a Vietnamese family tree / digital heritage app.

### Core Service Responsibilities

- Store family tree people, direct relationships, stories, timeline events, and media metadata.
- Expose read APIs for frontend tree rendering and profile pages.
- Calculate generation levels from a selected root ancestor and `parent_child` relationships.
- Keep write workflows behind auth-required APIs and role checks.
- Preserve a clean API contract for later React frontend integration.

### Technology Stack

- **Language:** Python `>=3.11`
- **Framework:** Django `>=5.2,<6.0`
- **API:** Django Ninja `>=1.4,<2.0`
- **Database:** PostgreSQL through `psycopg[binary]`
- **Admin:** Django Admin
- **Linting / formatting:** Ruff
- **Local infra:** Docker Compose for PostgreSQL

### Application Structure

```text
family-tree-be/
  config/
    settings.py        # Django settings
    urls.py            # top-level Ninja API, health check, admin routes
  family_tree/
    admin.py           # Django Admin setup and repair surface
    models/            # domain models split by resource
    services.py        # business logic, generation calculation, tree payloads
    urls.py            # v1 router assembly
    utils/             # small utilities, e.g. view auto-import
    views/
      response_schemas.py
      v1/
        families/
        people/
        media_assets/
        relationships/
        stories/
        timeline_events/
    migrations/
  docker-compose.yml
  Makefile
  pyproject.toml
```

### Router Pattern

`config.urls` owns the top-level `NinjaAPI` and mounts `family_tree.urls.v1_router` at `/api/v1`.

`family_tree.urls` mounts module/resource routers:

```text
/api/v1/family-tree/families/...
/api/v1/family-tree/people/...
/api/v1/family-tree/media-assets/...
/api/v1/family-tree/stories/...
/api/v1/family-tree/timeline-events/...
```

Endpoint shape:

```text
/api/{version}/{module}/{resource}/{action}/[id-{id}/]
```

Current session endpoints:

```text
/api/v1/auth/session/csrf/
/api/v1/auth/session/login/
/api/v1/auth/session/logout/
/api/v1/auth/session/me/
```

Current read endpoints:

```text
/api/v1/family-tree/families/list/
/api/v1/family-tree/families/get/id-{family_id}/
/api/v1/family-tree/families/tree/id-{family_id}/
/api/v1/family-tree/people/list/id-{family_id}/
/api/v1/family-tree/people/get/id-{person_id}/
/api/v1/family-tree/media-assets/list/id-{family_id}/
/api/v1/family-tree/stories/list/id-{family_id}/
/api/v1/family-tree/timeline-events/list/id-{family_id}/
/api/v1/family-tree/families/filter-options/id-{family_id}/
```

Current auth-required management endpoints:

```text
/api/v1/family-tree/people/manage-list/id-{family_id}/
/api/v1/family-tree/people/search/id-{family_id}/
/api/v1/family-tree/people/create/
/api/v1/family-tree/people/update/id-{person_id}/
/api/v1/family-tree/people/delete/id-{person_id}/
/api/v1/family-tree/relationships/list/id-{person_id}/
/api/v1/family-tree/relationships/create/
/api/v1/family-tree/relationships/delete/id-{relationship_id}/
```

### Data Flow

```text
Frontend request
  -> /api/v1/family-tree/<resource>/<action>/
  -> Ninja view function
  -> schema validation / response schema
  -> service/query logic
  -> Django ORM
  -> PostgreSQL
  -> typed JSON response
```

For family tree rendering:

```text
Family.root_person
  -> Relationship rows with relationship_type = parent_child
  -> calculate_generation_map()
  -> FamilyTreeSchema response
  -> frontend tree layout
```

## 📚 Domain-Specific Concepts

This is the heart of the project. Trust in the Force... and also in proper domain modeling.

### Family

`Family` is the container for one family tree. Even though the current product is primarily for one owner and one family, keeping `Family` lets the backend support dad-side and mom-side organization, future sharing, and clean data boundaries.

Important fields:

- `name`: human-readable family tree name.
- `slug`: stable URL/admin identifier.
- `root_person`: selected ancestor used to calculate display generations.

Rule: `Family.root_person` must belong to the same family.

### Person

`Person` is every person/name in the family tree. Each box or name from the paper tree becomes one `Person`.

Important fields:

- `full_name`: canonical stored name.
- `display_name`: optional shorter UI name.
- `gender`: `male`, `female`, `other`, `unknown`.
- `family_side`: `dad`, `mom`, `both`, `unknown`.
- `is_placeholder`: true when a missing/unknown ancestor is needed to preserve the tree structure.
- `generation`: optional display/cache field only.

Rule: do not use `Person.generation` as source of truth. It may be null, stale, or used only for admin convenience.

### Relationship

`Relationship` stores direct links between people. It is the source of truth for tree structure.

Core relationship types:

- `parent_child`: direct parent to direct child.
- `spouse`: marriage/partner relationship.

Additional supported types:

- `adoptive_parent_child`
- `guardian`
- `sibling_override`

For now, use `parent_child` and `spouse` unless the domain requires more precision.

Rules:

- A relationship cannot point from a person to themselves.
- `from_person`, `to_person`, and `family` must all belong together.
- Nephew, uncle, cousin, grandchild, and ancestor labels should be derived from direct relationships, not manually stored.

### Generation Calculation

Generation is calculated by distance from `Family.root_person` through `parent_child` relationships:

```text
root person = generation 1
root child = generation 2
root grandchild = generation 3
```

The implementation lives in `family_tree.services.calculate_generation_map`.

If an older ancestor is discovered later, add the older ancestor as a `Person`, connect the missing/direct relationships, and update `Family.root_person`. Do not mass-edit every existing person’s generation.

### Placeholder People

Sometimes the family knows that a relationship exists but not the missing person’s name. Use `Person.is_placeholder = True` to preserve structure.

Example:

```text
Known great-grandfather
  -> Unknown child
    -> Known grandchild
```

This avoids fake relationship shortcuts and lets the family fill missing names later.

### Archive Content

The backend supports family archive content:

- `MediaAsset`: photos, scans, documents, artifacts, video, audio, or other media.
- `Story`: biographies or family stories, with public/private visibility.
- `TimelineEvent`: life events, migration, marriage, memorials, milestones.

For now, store file URLs only. Do not implement file storage or upload flows unless requested.

### Access Model

Current access model:

- Public read API for viewer-facing pages.
- Auth-required writes through Django Ninja APIs and role checks.
- `FamilyMemberRole` controls management access. `owner` and `admin` can mutate; `viewer` cannot mutate.

Do not introduce public write endpoints.

## 🛠 Development Workflow

### API Feature Pattern

When adding a new API:

1. Add or update the model in `family_tree/models/<resource>.py` if persistence changes.
2. Add migrations and keep migration drift clean.
3. Add request and response schemas under `family_tree/views/v1/<resource>/schemas.py`.
4. Add a small endpoint module such as `list_<resource>_view.py` or `get_<resource>_view.py`.
5. Keep business rules in `family_tree/services.py` or a focused service module if complexity grows.
6. Register the resource router in `family_tree/urls.py` if it is a new resource.
7. Add tests for service behavior and API behavior.
8. Run validation commands before finishing.

### Code Organization Principles

- Prefer one model file per domain resource.
- Prefer one view module per endpoint/action.
- Prefer `ModelSchema` for simple output shapes, but add explicit fields for FK ids such as `family_id` and `person_id`.
- Keep schema imports acyclic and simple.
- Keep services framework-light where practical so they are easy to unit test.
- Keep API endpoints thin and readable.
- Keep names close to domain language: `Family`, `Person`, `Relationship`, `MediaAsset`, `Story`, `TimelineEvent`.
- Use `created_date` and `updated_date` directly on models, not a shared timestamp base class.

### Endpoint Naming

Use:

```text
/api/{version}/{module}/{resource}/{action}/[id-{id}/]
```

Examples:

```text
/api/v1/family-tree/people/get/id-{person_id}/
/api/v1/family-tree/stories/list/id-{family_id}/
```

For list-by-family endpoints, the current convention uses `id-{family_id}` as the scoped identifier.

### Quality Standards

- Target coverage: above 90%.
- Run `ruff check` before finishing Python changes.
- Run `python manage.py check` after Django changes.
- Run `makemigrations --check --dry-run` after model changes.
- Add tests for every new service or API behavior.
- Keep migrations intentional; do not accept surprise migrations without understanding why.

## 🧪 Testing Strategy

Tests are not fully built out yet. Add them as features land.

### Test Categories

- **Utils tests:** small helper behavior such as view-module import behavior if changed.
- **Service tests:** generation calculation, tree payload building, relationship traversal, edge cases.
- **Model tests:** validation rules, constraints, and domain invariants.
- **API tests:** Ninja endpoint response shape, routing, status codes, and public-read behavior.
- **Admin smoke tests:** only when admin customizations become more complex.

### High-Priority Test Cases

Generation calculation:

- No root person returns no calculated generations.
- Root person is generation 1.
- Children are generation 2.
- Grandchildren are generation 3.
- Multiple branches calculate correctly.
- Cycles or duplicate paths do not infinite-loop.

Relationship validation:

- Self-reference is rejected.
- Cross-family relationships are rejected.
- Duplicate relationship direction is rejected.

API behavior:

- Family list endpoint returns `FamilySchema`.
- Family tree endpoint returns family, people, relationships, and `calculated_generation`.
- Person get endpoint includes `calculated_generation`.
- Story list returns public stories only.

### Test Commands

```bash
make test
.venv/bin/python manage.py test family_tree -v 2 --keepdb
make coverage
```

## ❗ Important Notes

### Environment Configuration

Use `.env.example` as the source for required local variables:

```text
DJANGO_SECRET_KEY
DJANGO_DEBUG
DJANGO_ALLOWED_HOSTS
POSTGRES_DB
POSTGRES_USER
POSTGRES_PASSWORD
POSTGRES_HOST
POSTGRES_PORT
```

Settings are read in `config/settings.py`.

### Secrets

Never hardcode real secrets. The checked-in default secret is only for local development. Production must provide `DJANGO_SECRET_KEY` through environment configuration.

### Database

Local DB is PostgreSQL through Docker Compose. If checks warn that PostgreSQL is unreachable, start it with:

```bash
make up
```

Then run:

```bash
make migrate
```

### API Auth

Current API policy is public read plus auth-required management APIs. Do not add unauthenticated write endpoints.

### Common Pitfalls

- Do not calculate tree generation from `Person.generation`.
- Do not store derived relationship labels like nephew/cousin/uncle as primary facts.
- Do not bypass schemas in Ninja endpoints.
- Do not return private stories from public story endpoints.
- Do not put frontend-specific layout logic in the backend. The backend returns data; the frontend decides visual placement.
- Do not add broad abstractions just because future features might need them.

## 📊 Monitoring and Observability

Current observability is minimal.

Existing:

- `/health-check/` returns `{"status": "ok"}`.
- Django default logging is currently used.
- No Sentry, tracing, metrics, or structured logging stack is configured yet.

When production readiness becomes a priority:

- Add structured JSON logging.
- Add error tracking such as Sentry.
- Add request logging around API endpoints.
- Add health checks that can verify database connectivity if needed.
- Keep observability dependencies explicit and approved before adding them.

## Current Validation Baseline

Known-good commands from current work:

```bash
.venv/bin/ruff check .
.venv/bin/python manage.py check
.venv/bin/python manage.py makemigrations --check --dry-run
```

Expected caveat: migration drift checks may warn when PostgreSQL is not reachable, but should still report `No changes detected` when models and migrations match.

May the Force be with you... and with your well-documented codebase.
