.PHONY: test-app lint-app

test-app:
	cd app && .venv/bin/pytest --cov=airq_api --cov-report=term-missing

lint-app:
	cd app && .venv/bin/ruff check src tests && .venv/bin/mypy src tests
