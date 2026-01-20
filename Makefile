.PHONY: dev dev-backend dev-frontend test lint format install install-backend install-frontend clean help

# Default target - run both services
dev:
	@echo "Starting backend and frontend in parallel..."
	@make -j2 dev-backend dev-frontend

# Run backend with hot reload
dev-backend:
	cd backend && uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run frontend with hot reload
dev-frontend:
	cd frontend && pnpm dev

# Run backend tests
test:
	cd backend && uv run pytest -v

# Run backend linter
lint:
	cd backend && uv run ruff check .

# Format backend code
format:
	cd backend && uv run ruff format .

# Install all dependencies
install: install-backend install-frontend

# Install backend dependencies (including dev)
install-backend:
	cd backend && uv sync --extra dev

# Install frontend dependencies
install-frontend:
	cd frontend && pnpm install

# Clean build artifacts
clean:
	rm -rf backend/.venv
	rm -rf backend/__pycache__
	rm -rf backend/src/**/__pycache__
	rm -rf frontend/.nuxt
	rm -rf frontend/.output
	rm -rf frontend/node_modules
