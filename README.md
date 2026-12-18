# TaskBoard

[![CI](https://github.com/samsam-zrh/taskboard/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/samsam-zrh/taskboard/actions/workflows/ci.yml)

A small FastAPI app for managing tasks. Tasks are stored in memory and reset when the app restarts.

## Run locally

Use Python 3.11 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

On Windows PowerShell, use `.\.venv\Scripts\Activate.ps1` to activate the environment.

Open http://127.0.0.1:8000/docs to try the API. Use `GET /health` to check that the server is running.

Every `/tasks` request needs the `X-API-Key` header. The server reads the expected key from `TASKBOARD_API_KEY` (see `.env.example`).

| Method | Path | Action |
| --- | --- | --- |
| POST | /tasks | Create a task |
| GET | /tasks | List tasks |
| GET | /tasks/{task_id} | Read a task |
| PATCH | /tasks/{task_id} | Update the fields provided |
| DELETE | /tasks/{task_id} | Delete a task |

The FastAPI setup is in `app/main.py`. Task models are in `app/schemas.py` and the routes are in `app/routers/tasks.py`.

Copy `.env.example` to `.env` for local configuration when needed. Keep `.env` out of Git.

## Validation and tests

Titles are trimmed and must contain 1 to 200 characters. Descriptions are optional and limited to 2,000 characters. Status is `todo`, `in_progress` or `done`. Extra fields are rejected. Invalid input returns 422, and a valid but unknown ID returns 404.

PATCH keeps omitted fields unchanged. An explicit null for title or status is rejected.

Run `python -m pytest -v` from the project root.
