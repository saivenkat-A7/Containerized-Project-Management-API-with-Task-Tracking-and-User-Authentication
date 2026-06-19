"""
Integration tests for task CRUD endpoints, including project-ownership
based authorization.
"""


def register_and_login(client, email, password="StrongPass1"):
    client.post("/api/auth/register", json={"email": email, "password": password})
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_project(client, headers, name="Test Project"):
    response = client.post("/api/projects", json={"name": name}, headers=headers)
    return response.json()["id"]


class TestCreateTask:
    def test_create_task_returns_201(self, client, auth_headers):
        project_id = create_project(client, auth_headers)
        response = client.post(
            f"/api/projects/{project_id}/tasks",
            json={"title": "Write tests", "description": "Cover all endpoints", "status": "TODO"},
            headers=auth_headers,
        )
        assert response.status_code == 201
        body = response.json()
        assert body["title"] == "Write tests"
        assert body["status"] == "TODO"
        assert body["project_id"] == project_id

    def test_create_task_for_unowned_project_returns_403(self, client):
        headers_a = register_and_login(client, "taskOwnerA@example.com")
        headers_b = register_and_login(client, "taskOtherB@example.com")
        project_id = create_project(client, headers_a)

        response = client.post(
            f"/api/projects/{project_id}/tasks", json={"title": "Sneaky Task"}, headers=headers_b
        )
        assert response.status_code == 403

    def test_create_task_for_nonexistent_project_returns_404(self, client, auth_headers):
        response = client.post(
            "/api/projects/99999/tasks", json={"title": "Orphan Task"}, headers=auth_headers
        )
        assert response.status_code == 404

    def test_create_task_missing_title_returns_400(self, client, auth_headers):
        project_id = create_project(client, auth_headers)
        response = client.post(
            f"/api/projects/{project_id}/tasks", json={"description": "no title"}, headers=auth_headers
        )
        assert response.status_code == 400


class TestListTasks:
    def test_list_tasks_for_project(self, client, auth_headers):
        project_id = create_project(client, auth_headers)
        client.post(f"/api/projects/{project_id}/tasks", json={"title": "Task 1"}, headers=auth_headers)
        client.post(f"/api/projects/{project_id}/tasks", json={"title": "Task 2"}, headers=auth_headers)

        response = client.get(f"/api/projects/{project_id}/tasks", headers=auth_headers)
        assert response.status_code == 200
        assert len(response.json()) == 2


class TestGetUpdateDeleteTask:
    def test_get_task_by_id(self, client, auth_headers):
        project_id = create_project(client, auth_headers)
        create_resp = client.post(
            f"/api/projects/{project_id}/tasks", json={"title": "Single Task"}, headers=auth_headers
        )
        task_id = create_resp.json()["id"]

        response = client.get(f"/api/tasks/{task_id}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["title"] == "Single Task"

    def test_get_nonexistent_task_returns_404(self, client, auth_headers):
        response = client.get("/api/tasks/99999", headers=auth_headers)
        assert response.status_code == 404

    def test_update_task_status(self, client, auth_headers):
        project_id = create_project(client, auth_headers)
        create_resp = client.post(
            f"/api/projects/{project_id}/tasks", json={"title": "Update Me"}, headers=auth_headers
        )
        task_id = create_resp.json()["id"]

        response = client.put(
            f"/api/tasks/{task_id}", json={"status": "IN_PROGRESS"}, headers=auth_headers
        )
        assert response.status_code == 200
        assert response.json()["status"] == "IN_PROGRESS"

    def test_update_task_invalid_status_returns_400(self, client, auth_headers):
        project_id = create_project(client, auth_headers)
        create_resp = client.post(
            f"/api/projects/{project_id}/tasks", json={"title": "Bad Status"}, headers=auth_headers
        )
        task_id = create_resp.json()["id"]

        response = client.put(
            f"/api/tasks/{task_id}", json={"status": "NOT_A_REAL_STATUS"}, headers=auth_headers
        )
        assert response.status_code == 400

    def test_non_owner_cannot_access_task(self, client):
        headers_a = register_and_login(client, "taskOwner2A@example.com")
        headers_b = register_and_login(client, "taskOther2B@example.com")
        project_id = create_project(client, headers_a)
        create_resp = client.post(
            f"/api/projects/{project_id}/tasks", json={"title": "Private Task"}, headers=headers_a
        )
        task_id = create_resp.json()["id"]

        response = client.get(f"/api/tasks/{task_id}", headers=headers_b)
        assert response.status_code == 403

    def test_delete_task(self, client, auth_headers):
        project_id = create_project(client, auth_headers)
        create_resp = client.post(
            f"/api/projects/{project_id}/tasks", json={"title": "Delete Me"}, headers=auth_headers
        )
        task_id = create_resp.json()["id"]

        delete_resp = client.delete(f"/api/tasks/{task_id}", headers=auth_headers)
        assert delete_resp.status_code == 204

        get_resp = client.get(f"/api/tasks/{task_id}", headers=auth_headers)
        assert get_resp.status_code == 404
