.PHONY: install test format lint migrate run frontend-install frontend-test frontend-dev frontend-build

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


