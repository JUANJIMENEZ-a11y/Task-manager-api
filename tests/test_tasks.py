from tests.conftest import register_and_login


def _create(client, headers, **overrides):
    body = {"title": "Buy milk", **overrides}
    res = client.post("/tasks", json=body, headers=headers)
    assert res.status_code == 201
    return res.json()


def test_create_task_uses_defaults(client, auth_headers):
    task = _create(client, auth_headers)
    assert task["status"] == "pending"
    assert task["priority"] == "medium"


def test_empty_title_returns_422(client, auth_headers):
    res = client.post("/tasks", json={"title": ""}, headers=auth_headers)
    assert res.status_code == 422


def test_get_update_delete_flow(client, auth_headers):
    task = _create(client, auth_headers)
    url = f"/tasks/{task['id']}"

    assert client.get(url, headers=auth_headers).json()["title"] == "Buy milk"

    res = client.patch(url, json={"status": "done"}, headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["status"] == "done"
    assert res.json()["title"] == "Buy milk"  # untouched fields are preserved

    assert client.delete(url, headers=auth_headers).status_code == 204
    assert client.get(url, headers=auth_headers).status_code == 404


def test_filters_and_search(client, auth_headers):
    _create(client, auth_headers, title="Write report", priority="high")
    _create(client, auth_headers, title="Buy milk", status="done")
    _create(client, auth_headers, title="Call mom")

    res = client.get("/tasks?priority=high", headers=auth_headers).json()
    assert res["total"] == 1 and res["items"][0]["title"] == "Write report"

    res = client.get("/tasks?status=done", headers=auth_headers).json()
    assert res["total"] == 1 and res["items"][0]["title"] == "Buy milk"

    res = client.get("/tasks?search=MOM", headers=auth_headers).json()
    assert res["total"] == 1 and res["items"][0]["title"] == "Call mom"


def test_pagination(client, auth_headers):
    for i in range(3):
        _create(client, auth_headers, title=f"Task {i}")
    res = client.get("/tasks?page=1&page_size=2", headers=auth_headers).json()
    assert len(res["items"]) == 2 and res["total"] == 3
    res = client.get("/tasks?page=2&page_size=2", headers=auth_headers).json()
    assert len(res["items"]) == 1


def test_users_cannot_access_each_others_tasks(client, auth_headers):
    task = _create(client, auth_headers)
    other = register_and_login(client, email="luis@example.com")

    assert client.get(f"/tasks/{task['id']}", headers=other).status_code == 404
    assert client.delete(f"/tasks/{task['id']}", headers=other).status_code == 404
    assert client.get("/tasks", headers=other).json()["total"] == 0
