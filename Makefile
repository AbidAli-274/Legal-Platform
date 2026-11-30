.PHONY: install test format lint migrate run

install:
	pip install -r requirements-dev.txt

test:
	pytest

format:
	black .

lint:
	black --check .

migrate:
	python manage.py migrate

run:
	python manage.py runserver

agents-check:
	python scripts/validate_agent_config.py
