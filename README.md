# Task Manager API

REST API built with **FastAPI**, **SQLAlchemy 2.0** and **PostgreSQL**. Users register, log in (JWT) and manage their own tasks, with filtering, search and pagination.


**Live demo:** https://task-manager-api-juan.onrender.com/docs
> Hosted on Render's free tier: the first request after inactivity can take a minute while the service wakes up. Demo data may be reset when the service restarts.


## Features
- JWT authentication (OAuth2 password flow) with salted PBKDF2 password hashing
- Full CRUD for tasks, scoped per user (users can never see each other's data)
- Filtering by status/priority, title search and pagination
- Input validation with Pydantic v2 and proper HTTP status codes (201, 204, 401, 404, 409, 422)
- Automated tests with pytest (isolated in-memory SQLite) and CI with GitHub Actions
- Dockerized with PostgreSQL via Docker Compose
- Interactive docs at `/docs` (Swagger UI)

## Run with Docker
```bash
docker compose up --build
# API: http://localhost:8000  |  Docs: http://localhost:8000/docs
```

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload     # uses SQLite by default
pytest -v
```

## Endpoints
| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Create account |
| POST | `/auth/login` | Get JWT (`username` = email) |
| POST | `/tasks` | Create task |
| GET | `/tasks` | List tasks (`status`, `priority`, `search`, `page`, `page_size`) |
| GET | `/tasks/{id}` | Get one task |
| PATCH | `/tasks/{id}` | Partial update |
| DELETE | `/tasks/{id}` | Delete task |

## Quick example
```bash
curl -X POST localhost:8000/auth/register -H "Content-Type: application/json" \
  -d '{"email":"ana@example.com","password":"supersecret1"}'

TOKEN=$(curl -s -X POST localhost:8000/auth/login \
  -d "username=ana@example.com&password=supersecret1" | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

curl -X POST localhost:8000/tasks -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"title":"Write README","priority":"high"}'
```

## Project structure
```
app/
  main.py        # app + lifespan
  config.py      # env-based settings
  database.py    # engine, session, Base
  models.py      # SQLAlchemy models
  schemas.py     # Pydantic schemas
  security.py    # hashing + JWT
  deps.py        # current-user dependency
  routers/       # auth.py, tasks.py
tests/           # pytest suite
```

## Next steps
- Alembic migrations instead of `create_all`
- Refresh tokens and rate limiting
- Deploy (Render / Railway / Fly.io)
