.PHONY: help install install-dev test test-unit test-integration test-cov test-all \
        lint format type-check check clean build docs serve-docs benchmark

# Default target
help:
	@echo "Available commands:"
	@echo "  make install        - Install the package in production mode"
	@echo "  make install-dev    - Install the package with all development dependencies"
	@echo "  make test          - Run all tests"
	@echo "  make test-unit     - Run unit tests only"
	@echo "  make test-integration - Run integration tests only"
	@echo "  make test-cov      - Run tests with coverage report"
	@echo "  make test-all      - Run all tests including slow ones"
	@echo "  make lint          - Run ruff linter"
	@echo "  make format        - Format code with black"
	@echo "  make type-check    - Run mypy type checker"
	@echo "  make check         - Run all code quality checks (lint, format check, type-check)"
	@echo "  make clean         - Remove build artifacts and cache files"
	@echo "  make build         - Build distribution packages"
	@echo "  make docs          - Build documentation"
	@echo "  make serve-docs    - Serve documentation locally"
	@echo "  make benchmark     - Run performance benchmarks"

# Installation targets
install:
	pip install -e .

install-dev:
	pip install -e ".[all]"
	pre-commit install

# Testing targets
test:
	pytest tests/ -m "not slow" -v

test-unit:
	pytest tests/ -m "unit" -v

test-integration:
	pytest tests/ -m "integration" -v

test-cov:
	pytest tests/ --cov=fuzzy_infer --cov-report=term-missing --cov-report=html

test-all:
	pytest tests/ -v

# Code quality targets
lint:
	ruff check fuzzy_infer tests

format:
	black fuzzy_infer tests

format-check:
	black --check fuzzy_infer tests

type-check:
	mypy fuzzy_infer

check: format-check lint type-check

# Clean targets
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf .ruff_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf coverage.xml
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*~" -delete

# Build targets
build: clean
	python -m build

# Documentation targets
docs:
	cd docs && make html

serve-docs:
	python -m http.server 8000 --directory docs/_build/html

# Benchmark targets
benchmark:
	pytest tests/benchmarks/ --benchmark-only --benchmark-autosave

# Development workflow shortcuts
dev: install-dev

ci: check test-cov

release: check test-all build
	@echo "Ready for release! Don't forget to:"
	@echo "  1. Update version in pyproject.toml"
	@echo "  2. Update CHANGELOG.md"
	@echo "  3. Create git tag"
	@echo "  4. Run: twine upload dist/*"