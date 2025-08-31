run:
	poetry run uvicorn backend.server:create_app --factory --host 0.0.0.0 --port 9999

test:
	poetry run pytest -q

mypy:
	poetry run mypy backend

clean:
	rm -rf .pytest_cache .mypy_cache **/__pycache__ dist build

.PHONY: run test mypy clean
