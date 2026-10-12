from types import SimpleNamespace

from django.contrib.auth.models import AnonymousUser

from accounts.models import User
from services.decorators import IsAdminUser


def request_for(user):
    return SimpleNamespace(user=user)


def test_anonymous_is_denied():
    assert not IsAdminUser().has_permission(request_for(AnonymousUser()), None)


def test_regular_user_is_denied(db):
    user = User.objects.create_user("user@example.com", "pw-12345")
    assert not IsAdminUser().has_permission(request_for(user), None)


def test_staff_user_is_allowed(db):
    user = User.objects.create_user("staff@example.com", "pw-12345", is_staff=True)
    assert IsAdminUser().has_permission(request_for(user), None)
