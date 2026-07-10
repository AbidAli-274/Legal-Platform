import pytest

from accounts.models import User


def test_create_user_requires_email(db):
    with pytest.raises(ValueError):
        User.objects.create_user("", "pw")


def test_create_user_normalises_email(db):
    user = User.objects.create_user("Person@EXAMPLE.com", "pw-12345")
    assert user.email == "Person@example.com"
    assert user.check_password("pw-12345")
    assert not user.is_staff


def test_superuser_flags(db):
    user = User.objects.create_superuser("root@example.com", "pw-12345")
    assert user.is_staff and user.is_superuser


def test_login_returns_token(api_client, admin_user):
    response = api_client.post(
        "/auth/login/", {"email": "admin@example.com", "password": "pw-12345"}, format="json"
    )
    assert response.status_code == 200
    assert response.json()["token"]
    assert response.json()["is_staff"] is True


def test_login_rejects_bad_password(api_client, admin_user):
    response = api_client.post(
        "/auth/login/", {"email": "admin@example.com", "password": "wrong"}, format="json"
    )
    assert response.status_code == 400


def test_logout_revokes_token(admin_client):
    assert admin_client.post("/auth/logout/").status_code == 204
    assert admin_client.post("/auth/logout/").status_code == 401
