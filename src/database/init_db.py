"""
Database initialization and seeding script.

Creates all tables (if they do not already exist) and seeds at least
one test user with one associated project, satisfying the requirement
that the database auto-initializes on first startup.

Run automatically on application startup (see src/main.py), or manually via:
    docker-compose exec api python -m src.database.init_db
"""
import logging

from src.database.session import Base, engine, SessionLocal
from src.database.models import User, Project, Task, TaskStatus
from src.core.security import hash_password

logger = logging.getLogger("project_api")

SEED_USER_EMAIL = "testuser@example.com"
SEED_USER_PASSWORD = "TestPass123!"


def init_db() -> None:
    """Create all tables defined on the Base metadata."""
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created (or already exist).")


def seed_db() -> None:
    """Seed at least one test user and one project, idempotently."""
    db = SessionLocal()
    try:
        existing_user = db.query(User).filter(User.email == SEED_USER_EMAIL).first()
        if existing_user:
            logger.info("Seed data already present. Skipping seeding.")
            return

        user = User(email=SEED_USER_EMAIL, hashed_password=hash_password(SEED_USER_PASSWORD))
        db.add(user)
        db.commit()
        db.refresh(user)

        project = Project(
            name="Sample Project",
            description="A seeded sample project to verify the API works out of the box.",
            owner_id=user.id,
        )
        db.add(project)
        db.commit()
        db.refresh(project)

        task = Task(
            title="Sample Task",
            description="A seeded sample task under the sample project.",
            status=TaskStatus.TODO,
            project_id=project.id,
        )
        db.add(task)
        db.commit()

        logger.info(
            "Seeded database with test user '%s' (password: '%s'), project '%s', and one task.",
            SEED_USER_EMAIL,
            SEED_USER_PASSWORD,
            project.name,
        )
    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_db()
    seed_db()
