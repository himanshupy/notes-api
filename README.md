# Notes REST API (FastAPI + SQLite)

## Run
uvicorn app.main:app --reload

## Endpoints
- GET /health
- POST /notes
- GET /notes?q=&tag=&archived=&limit=&offset=&sort=
- GET /notes/{id}
- PATCH /notes/{id}
- PUT /notes/{id}
- DELETE /notes/{id}
