"""
Integration tests for project CRUD endpoints, including ownership
isolation between two distinct users.
"""
import pytest


def register_and_login(client, email, password="StrongPass1"):
    client.post("/api/auth/register", json={"email": email, "password": password})
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


class TestCreateProject:
    def test_create_project_returns_201(self, client, auth_headers):
        response = client.post(
            "/api/projects", json={"name": "Website Redesign", "description": "Q3 project"}, headers=auth_headers
        )
        assert response.status_code == 201
        body = response.json()
        assert body["name"] == "Website Redesign"
        assert body["id"] is not None

    def test_create_project_without_auth_returns_401(self, client):
        response = client.post("/api/projects", json={"name": "No Auth"})
        assert response.status_code == 401

    def test_create_project_missing_name_returns_400(self, client, auth_headers):
        response = client.post("/api/projects", json={"description": "no name"}, headers=auth_headers)
        assert response.status_code == 400


class TestListProjects:
    def test_list_returns_only_own_projects(self, client):
        headers_a = register_and_login(client, "userA@example.com")
        headers_b = register_and_login(client, "userB@example.com")

        client.post("/api/projects", json={"name": "A's Project"}, headers=headers_a)
        client.post("/api/projects", json={"name": "B's Project"}, headers=headers_b)

        response_a = client.get("/api/projects", headers=headers_a)
        assert response_a.status_code == 200
        names = [p["name"] for p in response_a.json()["items"]]
        assert "A's Project" in names
        assert "B's Project" not in names


class TestGetProject:
    def test_owner_can_get_project(self, client, auth_headers):
        create_resp = client.post("/api/projects", json={"name": "Mine"}, headers=auth_headers)
        project_id = create_resp.json()["id"]

        response = client.get(f"/api/projects/{project_id}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["name"] == "Mine"

    def test_non_owner_gets_403(self, client):
        headers_a = register_and_login(client, "ownerA@example.com")
        headers_b = register_and_login(client, "otherB@example.com")

        create_resp = client.post("/api/projects", json={"name": "Private"}, headers=headers_a)
        project_id = create_resp.json()["id"]

        response = client.get(f"/api/projects/{project_id}", headers=headers_b)
        assert response.status_code == 403

    def test_nonexistent_project_returns_404(self, client, auth_headers):
        response = client.get("/api/projects/99999", headers=auth_headers)
        assert response.status_code == 404


class TestUpdateProject:
    def test_owner_can_update_project(self, client, auth_headers):
        create_resp = client.post("/api/projects", json={"name": "Old Name"}, headers=auth_headers)
        project_id = create_resp.json()["id"]

        response = client.put(
            f"/api/projects/{project_id}", json={"name": "New Name"}, headers=auth_headers
        )
        assert response.status_code == 200
        assert response.json()["name"] == "New Name"

    def test_non_owner_cannot_update_project(self, client):
        headers_a = register_and_login(client, "owner2A@example.com")
        headers_b = register_and_login(client, "other2B@example.com")

        create_resp = client.post("/api/projects", json={"name": "Original"}, headers=headers_a)
        project_id = create_resp.json()["id"]

        response = client.put(
            f"/api/projects/{project_id}", json={"name": "Hacked"}, headers=headers_b
        )
        assert response.status_code == 403


class TestDeleteProject:
    def test_owner_can_delete_project(self, client, auth_headers):
        create_resp = client.post("/api/projects", json={"name": "To Delete"}, headers=auth_headers)
        project_id = create_resp.json()["id"]

        response = client.delete(f"/api/projects/{project_id}", headers=auth_headers)
        assert response.status_code == 204

        get_response = client.get(f"/api/projects/{project_id}", headers=auth_headers)
        assert get_response.status_code == 404

    def test_deleting_project_cascades_to_tasks(self, client, auth_headers):
        create_resp = client.post("/api/projects", json={"name": "Cascade Test"}, headers=auth_headers)
        project_id = create_resp.json()["id"]
        client.post(f"/api/projects/{project_id}/tasks", json={"title": "Task A"}, headers=auth_headers)

        delete_resp = client.delete(f"/api/projects/{project_id}", headers=auth_headers)
        assert delete_resp.status_code == 204

        tasks_resp = client.get(f"/api/projects/{project_id}/tasks", headers=auth_headers)
        assert tasks_resp.status_code == 404
