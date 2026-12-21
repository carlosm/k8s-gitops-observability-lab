.PHONY: test-app lint-app up e2e down

test-app:
	cd app && .venv/bin/pytest --cov=airq_api --cov-report=term-missing

lint-app:
	cd app && .venv/bin/ruff check src tests && .venv/bin/mypy src tests

up:
	kind create cluster --name gitops-lab --config kind/cluster.yaml
	docker build -t airq-api:local app
	kind load docker-image airq-api:local --name gitops-lab
	terraform -chdir=terraform/envs/local init
	terraform -chdir=terraform/envs/local apply -auto-approve

e2e:
	pytest -v tests/e2e

down:
	kind delete cluster --name gitops-lab
