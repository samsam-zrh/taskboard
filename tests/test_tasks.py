import pytest


def test_create_task(client):
    response = client.post("/tasks", json={"title": "Read the TD"})
    assert response.status_code == 200
    assert response.json()["status"] == "todo"


@pytest.mark.parametrize("payload", [
    {"title": " "},
    {"title": "x" * 201},
    {"title": "Read", "description": "x" * 2001},
    {"title": "Read", "status": "invalid"},
    {"title": "Read", "id": 999},
])
def test_invalid_task(client, payload):
    assert client.post("/tasks", json=payload).status_code == 422


@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
def test_missing_task(client, method):
    kwargs = {"json": {"status": "done"}} if method == "PATCH" else {}
    assert client.request(method, "/tasks/99", **kwargs).status_code == 404


@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
@pytest.mark.parametrize("task_id", ["0", "-1", "abc"])
def test_id_must_be_positive(client, method, task_id):
    kwargs = {"json": {"status": "done"}} if method == "PATCH" else {}
    assert client.request(method, f"/tasks/{task_id}", **kwargs).status_code == 422


def test_patch_status(client):
    task = client.post("/tasks", json={"title": "Read", "description": "Keep this"}).json()
    response = client.patch(f"/tasks/{task['id']}", json={"status": "done"})
    assert response.status_code == 200
    assert response.json() == {**task, "status": "done"}


@pytest.mark.parametrize("field", ["title", "status"])
def test_patch_rejects_null(client, field):
    task = client.post("/tasks", json={"title": "Read"}).json()
    response = client.patch(f"/tasks/{task['id']}", json={field: None})
    assert response.status_code == 422


def test_delete_task(client):
    task = client.post("/tasks", json={"title": "Read"}).json()
    url = f"/tasks/{task['id']}"
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


def test_read_tasks(client):
    assert client.get("/tasks").json() == []
    task = client.post("/tasks", json={"title": "Read the TD"}).json()

    assert client.get("/tasks").json() == [task]
    response = client.get(f"/tasks/{task['id']}")
    assert response.status_code == 200
    assert response.json() == task
