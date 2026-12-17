import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, update
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base, get_session
from app.main import app
from app.models import User

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://tickets:tickets@localhost:5440/tickets_test",
)

PASSWORD = "correct-password"

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine)


def _register_and_login(client: TestClient, email: str) -> dict[str, str]:
    client.post("/auth/register", json={"name": "Test", "email": email, "password": PASSWORD})
    resp = client.post("/auth/login", data={"username": email, "password": PASSWORD})
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}



@pytest.fixture
def client() -> Iterator[TestClient]:
    Base.metadata.create_all(bind=engine)      # fresh tables before each test

    def override_get_session() -> Iterator[Session]:
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_session] = override_get_session
    yield TestClient(app)

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)        # wipe the tables after each test


@pytest.fixture
def user_headers(client: TestClient) -> dict[str, str]:
    return _register_and_login(client, "user@example.com")


@pytest.fixture
def admin_headers(client: TestClient) -> dict[str, str]:
    headers = _register_and_login(client, "admin@example.com")
    with TestingSessionLocal() as session:
        session.execute(update(User).where(User.email == "admin@example.com").values(role="admin"))
        session.commit()
    return headers