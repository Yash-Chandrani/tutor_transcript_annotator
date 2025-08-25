.PHONY: help dev ui db test seed clean docker-build docker-run

help: ## Show this help message
	@echo "Tutor Transcript Annotator - Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

dev: ## Start FastAPI development server
	uvicorn src.app:app --reload --host localhost --port 8000

ui: ## Start Streamlit UI
	streamlit run ui/app.py --server.port 8501 --server.address localhost

db: ## Run database migrations
	python -m alembic upgrade head

db-init: ## Initialize Alembic (first time only)
	python -m alembic init alembic

db-migrate: ## Create new migration
	@read -p "Enter migration message: " message; \
	python -m alembic revision --autogenerate -m "$$message"

test: ## Run tests
	python -m pytest -v

seed: ## Load sample data
	python seed_data.py

clean: ## Clean up generated files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .pytest_cache
	rm -f *.db

docker-build: ## Build Docker image
	docker build -t tutor-annotator .

docker-run: ## Run with Docker
	docker run -p 8000:8000 -p 8501:8501 --env-file .env tutor-annotator

install: ## Install dependencies
	python -m pip install -r requirements.txt

format: ## Format code with black
	python -m black src/ ui/ tests/

lint: ## Lint code with flake8
	python -m flake8 src/ ui/ tests/

setup: ## Complete setup (install, db, seed)
	$(MAKE) install
	$(MAKE) db
	$(MAKE) seed
