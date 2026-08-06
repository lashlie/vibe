from conftest import client


def test_create_book(client):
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


def test_get_book(client):
    client.post(
        "/books/",
        json={
            "title": "Don Quijote",
            "author": "Miguel de Cervantes",
            "year": 1605,
            "isbn": "9781234567890",
        },
    )

    response = client.get("/books/1")

    assert response.status_code == 200
    assert response.json()["id"] == 1


def test_get_books(client):
    client.post(
        "/books/",
        json={
            "title": "Don Quijote",
            "author": "Miguel de Cervantes",
            "year": 1605,
            "isbn": "9781234567890",
        },
    )

    response = client.get("/books/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_book(client):
    client.post(
        "/books/",
        json={
            "title": "Don Quijote",
            "author": "Miguel de Cervantes",
            "year": 1605,
            "isbn": "9781234567890",
        },
    )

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


def test_search_by_title(client):
    client.post(
        "/books/",
        json={
            "title": "Don Quijote",
            "author": "Miguel de Cervantes",
            "year": 1605,
            "isbn": "9781234567890",
        },
    )

    response = client.get(
        "/books/search/title",
        params={"title": "Quijote"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_search_by_author(client):
    client.post(
        "/books/",
        json={
            "title": "Don Quijote",
            "author": "Miguel de Cervantes",
            "year": 1605,
            "isbn": "9781234567890",
        },
    )

    response = client.get(
        "/books/search/author",
        params={"author": "Cervantes"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_delete_book(client):
    client.post(
        "/books/",
        json={
            "title": "Don Quijote",
            "author": "Miguel de Cervantes",
            "year": 1605,
            "isbn": "9781234567890",
        },
    )

    response = client.delete("/books/1")

    assert response.status_code == 200


def test_create_book_validation(client):
    response = client.post(
        "/books/",
        json={
            "author": "Autor",
        },
    )

    assert response.status_code == 422