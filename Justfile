set windows-shell := ["powershell.exe", "-NoLogo", "-NoProfile", "-Command"]

default:
    @just --list

# Run update, lint, test, then report
all: update lint
    -just test
    just report

# Check and format code with ruff, then clean cache
lint:
    uvx ruff check --fix .
    uvx ruff format .
    uvx ruff clean

# Update uv itself
update:
    uv self update

# Run tests with pytest
test:
    uv run python -m pytest

# Open Allure report from allure-results/
report:
    allure serve allure-results
