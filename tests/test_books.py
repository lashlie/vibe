from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.dependencies import get_db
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

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_create_book():
    response = client.post(
        "/books/",
        json={
            "title": "Don Quijote",
            "author": "Miguel de Cervantes",
            "year": 1605,
            "isbn": "9781234567890",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Don Quijote"
    assert data["author"] == "Miguel de Cervantes"


def test_get_book():
    response = client.get("/books/1")

    assert response.status_code == 200
    assert response.json()["id"] == 1


def test_get_books():
    response = client.get("/books/")

    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_update_book():
    response = client.put(
        "/books/1",
        json={
            "title": "Don Quijote (Edición revisada)",
            "author": "Miguel de Cervantes",
            "year": 1605,
            "isbn": "9781234567890",
        },
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Don Quijote (Edición revisada)"


def test_search_by_title():
    response = client.get(
        "/books/search/title",
        params={"title": "Quijote"},
    )

    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_search_by_author():
    response = client.get(
        "/books/search/author",
        params={"author": "Cervantes"},
    )

    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_delete_book():
    response = client.delete("/books/1")

    assert response.status_code == 200


def test_create_book_validation():
    response = client.post(
        "/books/",
        json={
            "author": "Autor",
        },
    )

    assert response.status_code == 422