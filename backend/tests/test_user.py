from fastapi.testclient import TestClient


def test_create_user_success(client: TestClient) -> None:
    response = client.post(
        "/api/v1/users/",
        json={"name": "Шарандин Максим", "age": 20, "male": True},
    )
    assert response.status_code == 201
    user_id = response.json()
    assert isinstance(user_id, int)
    assert user_id == 1


def test_create_user_validation_error(client: TestClient) -> None:
    response = client.post(
        "/api/v1/users/",
        json={"name": "Иван", "age": "not-an-int"},
    )
    assert response.status_code == 422


def test_get_user_success(client: TestClient) -> None:
    created = client.post(
        "/api/v1/users/",
        json={"name": "Иванов Иван", "age": 21, "male": True},
    )
    user_id = created.json()

    response = client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    assert response.json() == {
        "id": user_id,
        "name": "Иванов Иван",
        "age": 21,
        "male": True,
    }


def test_get_user_not_found(client: TestClient) -> None:
    response = client.get("/api/v1/users/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_get_users_list(client: TestClient) -> None:
    client.post("/api/v1/users/", json={"name": "Анна", "age": 19, "male": False})
    client.post("/api/v1/users/", json={"name": "Пётр", "age": 22, "male": True})

    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 2
    assert {u["name"] for u in users} == {"Анна", "Пётр"}


def test_update_user_success(client: TestClient) -> None:
    created = client.post(
        "/api/v1/users/",
        json={"name": "Петров Алексей", "age": 20, "male": True},
    )
    user_id = created.json()

    update_resp = client.put(
        f"/api/v1/users/{user_id}",
        json={"name": "Петров А.С.", "age": 21},
    )
    assert update_resp.status_code == 204

    get_resp = client.get(f"/api/v1/users/{user_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Петров А.С."
    assert get_resp.json()["age"] == 21
    assert get_resp.json()["male"] is True


def test_update_user_not_found(client: TestClient) -> None:
    response = client.put("/api/v1/users/999", json={"name": "Unknown"})
    assert response.status_code == 404


def test_delete_user_success(client: TestClient) -> None:
    created = client.post(
        "/api/v1/users/",
        json={"name": "Сидоров Дмитрий", "age": 23, "male": True},
    )
    user_id = created.json()

    delete_resp = client.delete("/api/v1/users", params={"user_id": user_id})
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/api/v1/users/{user_id}")
    assert get_resp.status_code == 404


def test_delete_user_not_found(client: TestClient) -> None:
    response = client.delete("/api/v1/users", params={"user_id": 999})
    assert response.status_code == 404
