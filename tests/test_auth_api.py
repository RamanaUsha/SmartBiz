
def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == "test@example.com"
    assert data["user_id"] is not None
    assert "hashed_password" not in data


def test_register_duplicate_user(client):
    payload = {
        "email": "test@example.com",
        "password": "SecurePass123!"
    }

    first_response = client.post(
        "/auth/register",
        json=payload
    )

    second_response = client.post(
        "/auth/register",
        json=payload
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_register_invalid_email(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "invalid-email",
            "password": "SecurePass123!"
        }
    )

    assert response.status_code == 422


def test_register_short_password(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "short"
        }
    )

    assert response.status_code == 422


def test_login_success(client):
    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401


def test_login_unknown_user(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "SecurePass123!"
        }
    )

    assert response.status_code == 401


def test_protected_endpoint_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_protected_endpoint_with_valid_token(client):
    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"
    assert "hashed_password" not in response.json()


def test_protected_endpoint_with_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={
            "Authorization": "Bearer invalid.token.value"
        }
    )

    assert response.status_code == 401


def test_forgot_password_registered_email(client, monkeypatch):
    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )

    captured = {}

    def fake_send_email(recipient_email, reset_token):
        captured["email"] = recipient_email
        captured["token"] = reset_token

    monkeypatch.setattr(
        "app.api.auth.send_password_reset_email",
        fake_send_email
    )

    response = client.post(
        "/auth/forgot-password",
        json={"email": "test@example.com"}
    )

    assert response.status_code == 200
    assert "message" in response.json()
    assert captured["email"] == "test@example.com"
    assert captured["token"]


def test_forgot_password_unknown_email(client, monkeypatch):
    def fake_send_email(recipient_email, reset_token):
        raise AssertionError("Email should not be sent")

    monkeypatch.setattr(
        "app.api.auth.send_password_reset_email",
        fake_send_email
    )

    response = client.post(
        "/auth/forgot-password",
        json={"email": "unknown@example.com"}
    )

    assert response.status_code == 200
    assert "message" in response.json()


def test_reset_password_success_and_single_use(client, monkeypatch):
    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )

    captured = {}

    def fake_send_email(recipient_email, reset_token):
        captured["token"] = reset_token

    monkeypatch.setattr(
        "app.api.auth.send_password_reset_email",
        fake_send_email
    )

    client.post(
        "/auth/forgot-password",
        json={"email": "test@example.com"}
    )

    reset_token = captured["token"]

    response = client.post(
        "/auth/reset-password",
        json={
            "token": reset_token,
            "new_password": "NewSecurePass123!"
        }
    )

    assert response.status_code == 200

    login_response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "NewSecurePass123!"
        }
    )

    assert login_response.status_code == 200

    reused_response = client.post(
        "/auth/reset-password",
        json={
            "token": reset_token,
            "new_password": "AnotherSecurePass123!"
        }
    )

    assert reused_response.status_code == 400


def test_reset_password_expired_token(client, monkeypatch, db_session):
    from datetime import datetime, timedelta, timezone

    from app.models.password_reset_db import PasswordResetTokenDB
    from app.services.password_reset_service import hash_reset_token

    client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )

    captured = {}

    def fake_send_email(recipient_email, reset_token):
        captured["token"] = reset_token

    monkeypatch.setattr(
        "app.api.auth.send_password_reset_email",
        fake_send_email
    )

    client.post(
        "/auth/forgot-password",
        json={"email": "test@example.com"}
    )

    token_record = (
        db_session.query(PasswordResetTokenDB)
        .filter(
            PasswordResetTokenDB.token_hash
            == hash_reset_token(captured["token"])
        )
        .first()
    )

    token_record.expires_at = (
        datetime.now(timezone.utc) - timedelta(minutes=1)
    )
    db_session.commit()

    response = client.post(
        "/auth/reset-password",
        json={
            "token": captured["token"],
            "new_password": "NewSecurePass123!"
        }
    )

    assert response.status_code == 400
    assert "expired" in response.json()["detail"].lower()
