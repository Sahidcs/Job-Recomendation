# Makefile for Job Recommendation System

.PHONY: help install run dev test clean reset db-reset seed

help:
	@echo "Job Recommendation System - Available Commands"
	@echo ""
	@echo "  make install    - Install Python dependencies"
	@echo "  make run        - Run the Flask application"
	@echo "  make dev        - Run in development mode with auto-reload"
	@echo "  make test       - Run tests"
	@echo "  make seed       - Seed database with sample data"
	@echo "  make clean      - Clean up cache files"
	@echo "  make reset      - Reset database"
	@echo "  make quickstart - Show quick start guide"
	@echo ""

install:
	cd backend && pip install -r requirements.txt

run:
	cd backend && python app.py

dev:
	cd backend && FLASK_ENV=development python app.py

test:
	cd backend && python -m pytest tests/ -v

seed:
	cd backend && python -c "from app import app, db; app.app_context().push(); exec(open('seed_data.py').read())"

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".DS_Store" -delete

reset:
	rm -f backend/job_recommendation.db
	cd backend && python -c "from app import app, db; app.app_context().push(); db.create_all()"

db-reset: reset

quickstart:
	python quickstart.py

lint:
	cd backend && pylint models/ utils/ routes.py app.py

format:
	cd backend && black . --line-length=100

requirements:
	cd backend && pip freeze > requirements.txt

.DEFAULT_GOAL := help
