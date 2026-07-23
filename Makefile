SHELL := /bin/zsh

.PHONY: install frontend backend migrate test check dev

install:
	cd frontend && npm install
	cd backend && python3 -m venv .venv && source .venv/bin/activate && pip install -e '.[dev]'

migrate:
	cd backend && source .venv/bin/activate && alembic upgrade head

frontend:
	cd frontend && if [ ! -x node_modules/.bin/next ]; then npm install; fi && npm run dev

backend:
	@if lsof -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1; then \
		echo "Backend already running on http://127.0.0.1:8000"; \
	else \
		cd backend && if [ ! -d .venv ]; then python3 -m venv .venv; fi && source .venv/bin/activate && if ! python3 -c "import fastapi" >/dev/null 2>&1; then pip install -e '.[dev]'; fi && alembic upgrade head && uvicorn app.main:app --reload; \
	fi

test:
	cd backend && source .venv/bin/activate && pytest -q

check:
	cd backend && source .venv/bin/activate && ruff check . && pytest -q
	cd frontend && npm run lint && npm run typecheck && npm run build

dev:
	@if lsof -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1; then \
		echo "Backend already running on http://127.0.0.1:8000"; \
	else \
		cd backend && if [ ! -d .venv ]; then python3 -m venv .venv; fi && source .venv/bin/activate && if ! python3 -c "import fastapi" >/dev/null 2>&1; then pip install -e '.[dev]'; fi && alembic upgrade head && uvicorn app.main:app --reload & \
	fi
	cd frontend && if [ ! -x node_modules/.bin/next ]; then npm install; fi && npm run dev
