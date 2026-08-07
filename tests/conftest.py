from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import pytest

from app.database import Base
from app.dependencies import get_db
from app.security import get_current_user
from app.security import hash_password
from app import models
from main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


class TestUser:
    id = 1
    username = "admin"
    role = "admin"


def override_get_current_user():
    return TestUser()


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = (
    override_get_current_user
)


@pytest.fixture
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    return TestClient(app)


def create_admin(client):
    """
    Inserta un administrador directamente en la base de datos.
    """

    db = TestingSessionLocal()

    try:
        admin = (
            db.query(models.User)
            .filter(models.User.username == "admin")
            .first()
        )

        if admin is None:
            admin = models.User(
                username="admin",
                full_name="Administrator",
                email="admin@test.com",
                password_hash=hash_password("admin123"),
                role="admin",
            )

            db.add(admin)
            db.commit()

        return admin

    finally:
        db.close()


def get_admin_token(client):
    create_admin(client)

    response = client.post(
        "/auth/login",
        json={
            "username": "admin",
            "password": "admin123",
        },
    )

    assert response.status_code == 200

    return response.json()["access_token"]


def auth_headers(client):
    token = get_admin_token(client)

    return {
        "Authorization": f"Bearer {token}"
    }