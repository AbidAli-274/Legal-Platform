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

frontend-install:
	cd frontend && npm install

frontend-test:
	cd frontend && npm test

frontend-dev:
	cd frontend && npm run dev

frontend-build:
	cd frontend && npm run build
