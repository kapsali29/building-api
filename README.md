# Building Management API

## Run with Docker

```bash
docker compose up --build
```

- Health: http://localhost:8000/health
- API docs: http://localhost:8000/docs

## Run locally

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run uvicorn app.main:app --reload
```

## Checks

```bash
uv run pytest --cov=app
uv run ruff check .
uv run ruff format --check .
uv run mypy
```


```
curl -X POST http://localhost:8000/buildings -H "Content-Type: application/json" -d @data/building_data.json 
```