.PHONY: help install test lint format clean run

help:
	@echo "🎄 MagicMessage Backend - Available Commands"
	@echo ""
	@echo "  make install    - Install dependencies"
	@echo "  make test       - Run test suite with coverage"
	@echo "  make lint       - Run linters (ruff + pylint)"
	@echo "  make format     - Format code with ruff"
	@echo "  make clean      - Clean cache and build files"
	@echo "  make run        - Run development server"
	@echo ""

install:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

test:
	pytest tests/ -v --cov=app --cov-report=term-missing --cov-report=html

lint:
	@echo "Running Ruff..."
	ruff check app/
	@echo ""
	@echo "Running Pylint..."
	pylint app/ --disable=C0114,C0115,C0116,R0903,W0718 --max-line-length=120

format:
	ruff check app/ --fix
	ruff format app/

clean:
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf .ruff_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
