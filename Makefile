.PHONY: help sync-requirements install-dev clean

help:
	@echo "Available commands:"
	@echo "  make sync-requirements   - Generate requirements.txt from pyproject.toml (for Docker)"
	@echo "  make install-dev         - Install development dependencies with uv"
	@echo "  make install             - Install project dependencies with uv"
	@echo "  make clean               - Clean .uv cache and build artifacts"

sync-requirements:
	@echo "Syncing requirements.txt from pyproject.toml..."
	uv pip compile --no-header --no-annotate --python=3.12 --output-file requirements.txt pyproject.toml
	@echo "Generated requirements.txt"

install:
	uv sync --no-dev

install-dev:
	uv sync

clean:
	rm -rf .uv/
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache
	find . -name "*.pyc" -delete
