set windows-shell := ["powershell.exe", "-NoLogo", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command"]

default:
    @just --list

# Alias for listing available recipes
help:
    @just --list

# Run update, lint, test, then report
all: update lint
    -just test
    just report

# Check and format code with ruff, then clean cache
lint:
    uv run ruff check --fix .
    uv run ruff format .
    uv run ruff clean

# Verify lint and formatting without modifying files (used in CI)
lint-check:
    uv run ruff check .
    uv run ruff format --check .

# Update uv itself
update:
    uv self update

# Run tests with pytest
test *ARGS:
    uv run python -m pytest {{ARGS}}

# Run tests in headed browser mode for local debugging
test-headed *ARGS:
    uv run python -m pytest --headed {{ARGS}}

# Open Allure report from allure-results/
report:
    allure serve allure-results
