# Building Management API

A REST API that ingests a building model from JSON and lets you manage buildings and add doors between rooms.

## Docker

It creates `storage/` folder and executes docker compose for the API

```bash
./run.sh
```

- API: http://localhost:8000
- Interactive documentation: http://localhost:8000/docs

## Local

Requires [uv](https://docs.astral.sh/uv/).

```bash
# Install dependencies
./install_deps.sh

# Run the API locally
uv run uvicorn app.main:app --reload
```

### Testing

```bash
# Run pytest with coverage, ruff and mypy
./run_tests.sh

# Fix lint issues and format the code
./lint.sh
```

## Load the provided building

```bash
curl -X POST http://localhost:8000/buildings \
  -H "Content-Type: application/json" \
  -d @data/building_data.json
```

The response contains the building `id` used in the paths below.

## API

### Health

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| `GET` | `/health` | Service status | 200 | |

### Buildings

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| `POST` | `/buildings` | Create a building, optionally with floors | 201 | 422 |
| `GET` | `/buildings` | List active buildings | 200 | |
| `GET` | `/buildings/{building_id}` | Retrieve an active building | 200 | 404, 422 |
| `PATCH` | `/buildings/{building_id}` | Rename a building | 200 | 404, 409, 422 |
| `PATCH` | `/buildings/{building_id}/archive` | Archive a building | 200 | 404, 409, 422 |

### Floors

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| `GET` | `/buildings/{building_id}/floors` | List the floors of a building | 200 | 404, 409, 422 |

### Rooms

All paths start with `/buildings/{building_id}/floors/{level}`.

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| `GET` | `/rooms` | List the rooms of a floor | 200 | 404, 409, 422 |
| `GET` | `/rooms/{room_id}` | Retrieve a room | 200 | 404, 409, 422 |
| `GET` | `/rooms/{room_id}/adjacent_rooms` | List the IDs of adjacent rooms | 200 | 404, 409, 422 |
| `GET` | `/adjacent-without-door` | List pairs of adjacent rooms with no door between them | 200 | 404, 409, 422 |

### Doors

All paths start with `/buildings/{building_id}/floors/{level}`.

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| `GET` | `/doors` | List doors, optionally filtered with `?is_external=true` or `false` | 200 | 404, 409, 422 |
| `GET` | `/{room_a}/{room_b}/doors` | List the doors between two adjacent rooms | 200 | 404, 409, 422 |
| `POST` | `/doors` | Add a door between two adjacent rooms | 201 | 404, 409, 422 |

Example:

```bash
curl -X POST http://localhost:8000/buildings/{building_id}/floors/0/doors \
  -H "Content-Type: application/json" \
  -d '{"room_a": 6, "room_b": 13}'
```

```json
{ "id": 127034, "is_external": false, "connects_rooms": [6, 13] }
```

### Error codes

- **404**: the building, floor or room does not exist. `GET /buildings/{building_id}` also returns it for an archived building.
- **409**: the building is archived, or the two rooms are not adjacent.
- **422**: the request is invalid, for example an empty name or a malformed ID.
