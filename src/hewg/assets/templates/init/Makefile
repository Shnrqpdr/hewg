.DEFAULT_GOAL := help
.PHONY: help setup check

help: ## List targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "%-8s %s\n", $$$$1, $$$$2}'

setup: ## Install dependencies
	uv sync

check: ## Run lint and tests
	uv run ruff check .
	uv run ruff format --check .
	uv run pytest
