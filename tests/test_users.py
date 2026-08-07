def test_create_user(client):
    response = client.post(
        "/users/",
        json={
            "username": "jgarcia",
            "full_name": "Juan García",
            "email": "juan@example.com",
            "password": "password123",
            "role": "member",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["username"] == "jgarcia"
    assert data["role"] == "member"


def test_get_user(client):
    client.post(
        "/users/",
        json={
            "username": "jgarcia",
            "full_name": "Juan García",
            "email": "juan@example.com",
            "password": "password123",
            "role": "member",
        },
    )

    response = client.get("/users/1")

    assert response.status_code == 200
    assert response.json()["username"] == "jgarcia"


def test_delete_user_with_active_loan(client):
    client.post(
        "/users/",
        json={
            "username": "jgarcia",
            "full_name": "Juan García",
            "email": "juan@example.com",
            "password": "password123",
            "role": "member",
        },
    )

    client.post(
        "/books/",
        json={
            "title": "Don Quijote",
            "author": "Miguel de Cervantes",
            "year": 1605,
            "isbn": "9781234567890",
        },
    )

    client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 1,
        },
    )

    response = client.delete("/users/1")

    assert response.status_code == 400
    assert response.json()["detail"] == "User has active loans"