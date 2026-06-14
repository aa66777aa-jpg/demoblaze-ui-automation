.PHONY: lint test report all update help

help:
	@echo "Available targets:"
	@echo "  all    - Run update, lint, then test"
	@echo "  lint   - Check and format code with ruff, then clean cache"
	@echo "  test   - Run tests via run_tests.py"
	@echo "  report - Open Allure report from allure-results/"
	@echo "  update - Update uv itself"

all: update lint test

lint:
	uvx ruff check --fix .
	uvx ruff format .
	uvx ruff clean

update:
	uv self update

test:
	uv run python -m pytest
ifndef CI
ifndef GITHUB_ACTIONS
	allure serve allure-results
endif
endif

report:
	allure serve allure-results
