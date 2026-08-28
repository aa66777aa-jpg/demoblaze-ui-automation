set windows-shell := ["powershell.exe", "-NoLogo", "-NoProfile", "-Command"]

default: help

help:
    @echo "Available recipes:"
    @echo "  all    - Run update, lint, test, then report"
    @echo "  lint   - Check and format code with ruff, then clean cache"
    @echo "  test   - Run tests via run_tests.py"
    @echo "  report - Open Allure report from allure-results/"
    @echo "  update - Update uv itself"

all: update lint
    -just test
    just report

lint:
    uvx ruff check --fix .
    uvx ruff format .
    uvx ruff clean

update:
    uv self update

test:
    uv run python -m pytest

report:
    allure serve allure-results
