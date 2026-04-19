# Makefile for Fisher Info

.PHONY: help install dev test lint format type-check clean dev-start dev-stop

help:
	@echo "Fisher Info - Makefile"
	@echo ""
	@echo "Available commands:"
	@echo "  install     Install dependencies"
	@echo "  dev         Install development dependencies"
	@echo "  test        Run tests"
	@echo "  lint        Run linter"
	@echo "  format      Format code"
	@echo "  type-check  Run type checker"
	@echo "  clean       Clean build artifacts"
	@echo "  dev-start   Start development services (Redis + Qdrant)"
	@echo "  dev-stop    Stop development services"
	@echo "  run         Run the application"
	@echo "  docker-up   Start services with Docker"
	@echo "  docker-down Stop Docker services"

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest tests/ -v --cov=fisher_info --cov-report=term-missing

test-unit:
	pytest tests/unit/ -v

test-integration:
	pytest tests/integration/ -v

lint:
	flake8 fisher_info/ tests/

format:
	black fisher_info/ tests/
	isort fisher_info/ tests/

type-check:
	mypy fisher_info/

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf __pycache__/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

dev-start:
	@echo "Starting development services..."
	@if ! pgrep redis-server > /dev/null; then \
		echo "Starting Redis..."; \
		redis-server --daemonize yes; \
	else \
		echo "Redis is already running"; \
	fi
	@if ! docker ps | grep qdrant > /dev/null; then \
		echo "Starting Qdrant with Docker..."; \
		docker run -d -p 6333:6333 -p 6334:6334 \
			-v $(shell pwd)/qdrant_storage:/qdrant/storage \
			qdrant/qdrant; \
	else \
		echo "Qdrant is already running"; \
	fi
	@echo "Development services started"

dev-stop:
	@echo "Stopping development services..."
	@if pgrep redis-server > /dev/null; then \
		echo "Stopping Redis..."; \
		pkill redis-server; \
	else \
		echo "Redis is not running"; \
	fi
	@if docker ps | grep qdrant > /dev/null; then \
		echo "Stopping Qdrant..."; \
		docker stop $$(docker ps -q --filter ancestor=qdrant/qdrant); \
	else \
		echo "Qdrant is not running"; \
	fi
	@echo "Development services stopped"

run:
	uvicorn fisher_info.app.main:app --host 0.0.0.0 --port 8000 --reload

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

coverage:
	pytest tests/ --cov=fisher_info --cov-report=html
	@echo "Coverage report generated at htmlcov/index.html"

pre-commit:
	pre-commit run --all-files

setup-pre-commit:
	pre-commit install

health-check:
	@echo "Checking service health..."
	@echo "Redis: $$(redis-cli ping 2>/dev/null || echo 'NOT RUNNING')"
	@echo "Qdrant: $$(curl -s http://localhost:6333/collections 2>/dev/null | grep -q 'collections' && echo 'RUNNING' || echo 'NOT RUNNING')"

reset-db:
	@echo "Resetting databases..."
	@redis-cli FLUSHALL 2>/dev/null || echo "Redis not running or failed to reset"
	@curl -X DELETE "http://localhost:6333/collections/fisher_info" 2>/dev/null || echo "Qdrant collection reset failed or not running"
	@echo "Databases reset"

.PHONY: help