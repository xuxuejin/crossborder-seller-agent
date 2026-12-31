.PHONY: dev lint test

PORT ?= 3001

dev:
	uv run fastapi dev --port $(PORT)

lint:
	uv run ruff check .

test:
	uv run pytest