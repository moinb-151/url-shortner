def test_register_user(client):
    response = client.post(
        "/api/v1/users/register",
        json={
            "name": "Test User",
            "email": "test4@example.com",
            "password": "strongpassword123",
            "confirm_password": "strongpassword123",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "test4@example.com"
    assert "password" not in response.json()


def test_login_user(client):
    response = client.post(
        "/api/v1/users/login",
        json={
            "email": "test4@example.com",
            "password": "strongpassword123",
        },
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Login successful"
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()
