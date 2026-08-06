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