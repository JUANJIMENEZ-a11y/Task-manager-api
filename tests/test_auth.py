def test_register_and_login(client):
    res = client.post(
        "/auth/register", json={"email": "Ana@Example.com", "password": "supersecret1"}
    )
    assert res.status_code == 201
    assert res.json()["email"] == "ana@example.com"
    assert "password" not in res.json()

    res = client.post(
        "/auth/login", data={"username": "ana@example.com", "password": "supersecret1"}
    )
    assert res.status_code == 200
    assert res.json()["token_type"] == "bearer"


def test_duplicate_email_returns_409(client):
    body = {"email": "ana@example.com", "password": "supersecret1"}
    assert client.post("/auth/register", json=body).status_code == 201
    assert client.post("/auth/register", json=body).status_code == 409


def test_short_password_returns_422(client):
    res = client.post("/auth/register", json={"email": "ana@example.com", "password": "123"})
    assert res.status_code == 422


def test_wrong_password_returns_401(client):
    client.post("/auth/register", json={"email": "ana@example.com", "password": "supersecret1"})
    res = client.post("/auth/login", data={"username": "ana@example.com", "password": "nope"})
    assert res.status_code == 401


def test_protected_routes_require_token(client):
    assert client.get("/tasks").status_code == 401
    assert client.get("/tasks", headers={"Authorization": "Bearer garbage"}).status_code == 401
