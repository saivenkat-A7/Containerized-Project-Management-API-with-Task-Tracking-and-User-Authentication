"""
Integration tests for authentication endpoints: register, login,
and the authenticated /users/me endpoint. Exercises the full
request -> router -> service -> repository -> DB cycle.
"""


class TestRegister:
    def test_register_success_returns_201(self, client):
        response = client.post(
            "/api/auth/register", json={"email": "bob@example.com", "password": "StrongPass1"}
        )
        assert response.status_code == 201
        body = response.json()
        assert body["user"]["email"] == "bob@example.com"
        assert "hashed_password" not in body["user"]

    def test_register_duplicate_email_returns_409(self, client):
        payload = {"email": "dup@example.com", "password": "StrongPass1"}
        client.post("/api/auth/register", json=payload)
        response = client.post("/api/auth/register", json=payload)
        assert response.status_code == 409

    def test_register_invalid_email_returns_400(self, client):
        response = client.post(
            "/api/auth/register", json={"email": "not-an-email", "password": "StrongPass1"}
        )
        assert response.status_code == 400

    def test_register_short_password_returns_400(self, client):
        response = client.post(
            "/api/auth/register", json={"email": "short@example.com", "password": "short"}
        )
        assert response.status_code == 400


class TestLogin:
    def test_login_success_returns_token(self, client, registered_user):
        response = client.post(
            "/api/auth/login",
            json={"email": registered_user["email"], "password": registered_user["password"]},
        )
        assert response.status_code == 200
        body = response.json()
        assert "access_token" in body
        assert body["token_type"] == "bearer"

    def test_login_wrong_password_returns_401(self, client, registered_user):
        response = client.post(
            "/api/auth/login", json={"email": registered_user["email"], "password": "WrongPass1"}
        )
        assert response.status_code == 401

    def test_login_nonexistent_user_returns_401(self, client):
        response = client.post(
            "/api/auth/login", json={"email": "ghost@example.com", "password": "AnyPass1"}
        )
        assert response.status_code == 401


class TestUsersMe:
    def test_get_current_user_returns_profile(self, client, auth_headers, registered_user):
        response = client.get("/api/users/me", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["email"] == registered_user["email"]

    def test_get_current_user_without_token_returns_401(self, client):
        response = client.get("/api/users/me")
        assert response.status_code == 401

    def test_get_current_user_with_invalid_token_returns_401(self, client):
        response = client.get("/api/users/me", headers={"Authorization": "Bearer invalid.token.here"})
        assert response.status_code == 401
