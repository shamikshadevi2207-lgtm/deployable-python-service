# Deployable Python Service

A production-style FastAPI REST service with request validation, CRUD endpoints, automated tests, Docker containerization, GitHub Actions CI, environment-based configuration, and deployment instructions.

## Features
- FastAPI interactive docs at `/docs` and OpenAPI at `/openapi.json`
- Health check at `/health`
- Item CRUD API with Pydantic validation
- Configurable service name and API key using environment variables
- Consistent HTTP errors and request logging
- Pytest automated tests
- Docker and Docker Compose support
- GitHub Actions test workflow

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Service welcome and docs link |
| GET | `/health` | Health status |
| GET | `/items` | List items |
| POST | `/items` | Create item |
| GET | `/items/{item_id}` | Get one item |
| PUT | `/items/{item_id}` | Update item |
| DELETE | `/items/{item_id}` | Delete item |

## Configuration
Copy `.env.example` to `.env` and set values. `SERVICE_NAME` changes the service title. `API_KEY` optionally enables simple API-key protection on item routes; leave it blank to disable protection. Send the configured key in the `X-API-Key` header. Do not commit real secrets to GitHub.

## Run tests

```bash
pytest -v
```

## Run with Docker

```bash
docker build -t deployable-python-service .
docker run --rm -p 8000:8000 deployable-python-service
```

Or use Docker Compose:

```bash
docker compose up --build
```

## Deploy
This app can be deployed to any host that runs Docker or Python web services (for example Render, Railway, or a VM). For a Docker-based host, build from this repository and expose port `8000`. Set environment variables in the hosting dashboard rather than hardcoding secrets. Configure the start command as `uvicorn app.main:app --host 0.0.0.0 --port 8000` if the host runs Python directly.

## Note
This sample stores items in memory, so data resets whenever the service restarts. Use the separate database-backed task for persistent storage. The optional API-key check is a learning/demo protection mechanism; production systems should use robust identity, HTTPS, secret management, and a stronger authorization strategy.
