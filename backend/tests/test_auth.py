EMAIL = "ana@example.com"
PASSWORD = "contraseña-segura"


def register(client, email=EMAIL, password=PASSWORD):
    return client.post("/auth/register", json={ "email": email, "password": password })


def login(client, password=PASSWORD):
    return client.post("/auth/login", data={ "username": EMAIL, "password": password })


def test_register_login_and_me(db_client):
    response = register(db_client)
    assert response.status_code == 201
    assert response.json()["email"] == EMAIL
    assert "password" not in response.json()
    assert "password_hash" not in response.json()

    token = login(db_client).json()["access_token"]

    me = db_client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == EMAIL


def test_duplicate_email_is_rejected(db_client):
    register(db_client)
    assert register(db_client).status_code == 409


def test_wrong_password_is_rejected(db_client):
    register(db_client)
    assert login(db_client, password="otra-contraseña").status_code == 401


def test_short_password_is_rejected(db_client):
    assert register(db_client, password="corta").status_code == 422


def test_me_requires_a_token(db_client):
    assert db_client.get("/auth/me").status_code == 401


def test_me_rejects_a_forged_token(db_client):
    response = db_client.get("/auth/me", headers={"Authorization": "Bearer inventado"})
    assert response.status_code == 401