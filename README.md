# Family Tree Backend

Django backend for the Family Tree app.

## Stack

- Django
- Django Ninja
- PostgreSQL
- Django Admin

## Local Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
docker compose up -d postgres
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

API docs will be available at:

```text
http://127.0.0.1:8000/api/docs
```

Health check:

```text
http://127.0.0.1:8000/health-check/
```

Endpoint pattern:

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

Auth-required management endpoints:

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

## Common Commands

```bash
make up
make migrate
make check
make migrations-check
make coverage
make ruff-check
make run
```

## Deployment Pipeline

GitHub Actions runs Ruff, formatting checks, Django checks, migration drift checks, tests, Docker image smoke test, Docker Hub push, and Watchtower deployment on pushes to `main`.

Required repository secrets:

```text
DOCKERHUB_USERNAME
DOCKERHUB_TOKEN
WATCHTOWER_TOKEN
WATCHTOWER_URL
```

`WATCHTOWER_IP` is also supported as a fallback for the Horizon-style `http://<ip>:8099/v1/update` endpoint.

The pushed image is:

```text
<DOCKERHUB_USERNAME>/family-tree-be:latest
```

The current container command uses Django's built-in server to avoid adding a production dependency without approval. Before real production traffic, add an approved WSGI server such as Gunicorn and switch the Docker command to it.

## Data Model

The backend stores direct relationships as source of truth:

- `Person`: each person in the family tree.
- `Relationship`: direct links such as `parent_child` and `spouse`.
- `Family.root_person`: selected root ancestor for calculating display generations.
- `MediaAsset`, `Story`, `TimelineEvent`: optional family archive content.

Generation should be calculated from `Family.root_person` through `parent_child` relationships. `Person.generation` is nullable and should only be treated as a cached/display field.
