
.PHONY: install run test test-unit test-integration test-quality lint format check up down logs clean

install:
	pip install -r requirements.txt

run:
	python -m app.main

test:
	pytest

test-unit:
	pytest tests/unit

test-integration:
	pytest tests/integration

test-quality:
	pytest tests/quality

lint:
	ruff check app tests

format:
	ruff format app tests

check:
	ruff check app tests
	ruff format --check app tests
	pytest

up:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f

clean:
	docker compose down -v
