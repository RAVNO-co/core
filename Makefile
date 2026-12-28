format:
	poetry run ruff format
	poetry run ruff check --fix
	zizmor .github/workflows/ --fix --pedantic

lint:
	poetry check
	poetry run ruff check
	poetry run mypy src tests
	poetry run sqlspec verify
	poetry run sqlfluff lint --dialect postgres src
	zizmor .github/workflows/ --pedantic
	hadolint Dockerfile -t style

test:
	poetry run pytest --keep-containers

coverage:
	poetry run pytest --keep-containers --cov=src --cov-report=term-missing:skip-covered

make-migration:
	poetry run sqlspec create-migration

migrate:
	poetry run sqlspec upgrade

