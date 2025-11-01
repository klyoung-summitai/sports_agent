.PHONY: help install dev-setup start stop restart logs test lint format clean db-init

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install Python dependencies
	pip install -r requirements.txt

dev-setup: ## Setup development environment
	cp .env.example .env
	@echo "Please edit .env with your configuration"

start: ## Start all services with Docker Compose
	docker-compose up -d

stop: ## Stop all services
	docker-compose down

restart: ## Restart all services
	docker-compose restart

logs: ## Show logs from all services
	docker-compose logs -f

logs-api: ## Show API logs only
	docker-compose logs -f api

test: ## Run tests
	pytest tests/ -v --cov=src --cov-report=html

test-unit: ## Run unit tests only
	pytest tests/unit/ -v

test-integration: ## Run integration tests only
	pytest tests/integration/ -v

lint: ## Run linting
	flake8 src/
	mypy src/

format: ## Format code with black
	black src/

clean: ## Clean up temporary files
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf htmlcov
	rm -rf dist
	rm -rf build

db-init: ## Initialize database schema
	docker-compose exec postgres psql -U postgres -d sports_agent -f /docker-entrypoint-initdb.d/schema.sql

db-reset: ## Reset database (WARNING: deletes all data)
	docker-compose down -v
	docker-compose up -d postgres
	sleep 5
	make db-init

dev: ## Run development server locally
	uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

shell: ## Open Python shell with app context
	python -i -c "from src.main import app; from src.presentation.container import Container"

docker-build: ## Build Docker image
	docker build -t sports-agent:latest .

docker-run: ## Run Docker container
	docker run -p 8000:8000 --env-file .env sports-agent:latest

health: ## Check service health
	curl http://localhost:8000/status/health

api-docs: ## Open API documentation
	@echo "Opening API docs at http://localhost:8000/docs"
	open http://localhost:8000/docs || xdg-open http://localhost:8000/docs

setup-ollama: ## Setup Ollama with llama2 model
	docker-compose exec ollama ollama pull llama2

check: lint test ## Run all checks (lint + test)
