.PHONY: install backend test lint format clean

install:
	python3 -m pip install -r backend/requirements.txt

backend:
	cd backend && uvicorn app.main:app --reload

test:
	cd backend && pytest -q

lint:
	cd backend && python3 -m compileall -q app

format:
	python3 -m pip install black ruff && black backend/app backend/tests && ruff check --fix backend/app backend/tests

clean:
	find backend -type d -name __pycache__ -prune -exec rm -rf {} +
