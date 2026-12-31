# Building Management API

A REST API that ingests a building model from JSON and lets you create, read, update and archive buildings.

## Docker
 
```bash
mkdir -p storage
docker compose up --build
```
- API: http://localhost:8000
- Interactive documentation: http://localhost:8000/docs
## Run locally

## Local

```bash
# install dependencies
./install_deps.sh

# Run the API locally
uv run uvicorn app.main:app --reload
```

### Testing

```bash
# Executes pytest, ruff and mypy
./run_all_tests.sh

# Run linters
./lint.sh
```

## API
 
| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| `GET` | `/health` | Service status | 200 | |
| `POST` | `/buildings` | Create a building, optionally with floors | 201 | 422 |
| `GET` | `/buildings` | List active buildings | 200 | |
| `GET` | `/buildings/{building_id}` | Retrieve an active building | 200 | 404, 422 |
| `PATCH` | `/buildings/{building_id}` | Rename a building | 200 | 404, 409, 422 |
| `PATCH` | `/buildings/{building_id}/archive` | Archive a building | 200 | 404, 409, 422 |
 
- **404**: the building does not exist. `GET` also returns it for an archived building.
- **409**: the building is archived, so it cannot be changed or archived again.
- **422**: the request is invalid, for example an empty name or a malformed ID.

### Load the provided building
 
```bash
curl -X POST http://localhost:8000/buildings \
  -H "Content-Type: application/json" \
  -d @data/building.json
```
