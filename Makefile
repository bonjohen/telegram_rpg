.PHONY: init-db seed lint test run-bot run-api format

init-db:
	python -c "from src.db.connection import init_db; init_db()"

seed: init-db
	python scripts/seed.py

lint:
	ruff check src/ tests/ scripts/
	ruff format --check src/ tests/ scripts/

format:
	ruff format src/ tests/ scripts/

test:
	pytest tests/ -v

run-bot:
	python -m src.bot.app

run-api:
	uvicorn src.api.app:app --reload --port 8000
