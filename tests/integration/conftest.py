"""
Shared pytest fixtures for integration tests.

Uses an in-memory SQLite database (instead of the PostgreSQL container)
so integration tests can run quickly and in isolation, while still
exercising the full request -> router -> service -> repository -> DB
flow through the real FastAPI app. The docker-compose setup is still
the source of truth for the production/PostgreSQL environment.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from src.database.session import Base, get_db
from src.main import app

SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

# Remove the real startup handlers (which target the production Postgres
# engine via init_db/seed_db) so the TestClient doesn't try to connect
# to a real database during tests. The setup_database fixture above
# handles table creation against the in-memory SQLite engine instead.
app.router.on_startup.clear()


@pytest.fixture(scope="function")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def registered_user(client):
    payload = {"email": "alice@example.com", "password": "StrongPass1"}
    client.post("/api/auth/register", json=payload)
    return payload


@pytest.fixture()
def auth_headers(client, registered_user):
    response = client.post(
        "/api/auth/login",
        json={"email": registered_user["email"], "password": registered_user["password"]},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
