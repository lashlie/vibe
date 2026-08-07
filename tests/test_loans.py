def create_user(client):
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


def create_book(client):
    client.post(
        "/books/",
        json={
            "title": "Don Quijote",
            "author": "Miguel de Cervantes",
            "year": 1605,
            "isbn": "9781234567890",
        },
    )


def test_create_loan(client):
    create_user(client)
    create_book(client)

    response = client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 1,
        },
    )

    assert response.status_code == 201


def test_book_already_loaned(client):
    create_user(client)
    create_book(client)

    client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 1,
        },
    )

    response = client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 1,
        },
    )

    assert response.status_code == 400


def test_return_loan(client):
    create_user(client)
    create_book(client)

    client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 1,
        },
    )

    response = client.post("/loans/1/return")

    assert response.status_code == 200


def test_return_non_active_loan(client):
    create_user(client)
    create_book(client)

    client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 1,
        },
    )

    client.post("/loans/1/return")

    response = client.post("/loans/1/return")

    assert response.status_code == 400


def test_get_active_loans(client):
    create_user(client)
    create_book(client)

    client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 1,
        },
    )

    response = client.get("/loans/active")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_create_loan_invalid_user(client):
    create_book(client)

    response = client.post(
        "/loans/",
        json={
            "user_id": 999,
            "book_id": 1,
        },
    )

    assert response.status_code == 404


def test_create_loan_invalid_book(client):
    create_user(client)

    response = client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 999,
        },
    )

    assert response.status_code == 404


def test_user_loan_limit(client):
    create_user(client)

    for i in range(1, 5):
        client.post(
            "/books/",
            json={
                "title": f"Libro {i}",
                "author": "Autor",
                "year": 2020,
                "isbn": f"978000000000{i}",
            },
        )

    response = client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 1,
        },
    )
    assert response.status_code == 201

    response = client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 2,
        },
    )
    assert response.status_code == 201

    response = client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 3,
        },
    )
    assert response.status_code == 201

    response = client.post(
        "/loans/",
        json={
            "user_id": 1,
            "book_id": 4,
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "User loan limit reached"