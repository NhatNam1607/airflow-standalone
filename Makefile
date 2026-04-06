.PHONY: help sync-requirements install-dev clean

help:
	@echo "Available commands:"
	@echo "  make sync-requirements   - Generate requirements.txt from pyproject.toml"
	@echo "  make install             - Install production dependencies"
	@echo "  make install-dev         - Install all dependencies (including dev)"
	@echo "  make lint                - Run ruff for linting"
	@echo "  make format              - Run ruff for formatting"
	@echo "  make test                - Run pytest for DAG integrity"
	@echo "  make check               - Run lint, format and test"
	@echo "  make clean               - Clean cache and build artifacts"

sync-requirements:
	@echo "Syncing requirements.txt from pyproject.toml..."
	uv pip compile --no-header --no-annotate --python=3.12 --output-file requirements.txt pyproject.toml
	@echo "Generated requirements.txt"

install:
	uv sync --no-dev

install-dev:
	uv sync

lint:
	uv run ruff check .

format:
	uv run ruff format .

test:
	uv run pytest tests/

check: lint format test

clean:
	rm -rf .uv/
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -delete
