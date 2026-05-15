PHONY: test
test:
	.venv/bin/python manage.py test -v 2 --no-input --keepdb

coverage:
	.venv/bin/coverage run manage.py test -v 2 --no-input --keepdb
	.venv/bin/coverage report -m --fail-under=90

ruff-format:
	.venv/bin/ruff format

ruff-check:
	.venv/bin/ruff check --fix

check:
	.venv/bin/python manage.py check

migrations-check:
	.venv/bin/python manage.py makemigrations --check --dry-run

up:
	docker compose up -d postgres

down:
	docker compose down

migrate:
	.venv/bin/python manage.py migrate

run:
	.venv/bin/python manage.py runserver
