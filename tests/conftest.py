import pytest
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from accounts.models import User
from firms.models import Firm


@pytest.fixture
def firm(db):
    return Firm.objects.create(name="Acme LLP", domain="acme.example")


@pytest.fixture
def admin_user(db):
    return User.objects.create_user("admin@example.com", "pw-12345", is_staff=True)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_client(admin_user):
    client = APIClient()
    token, _ = Token.objects.get_or_create(user=admin_user)
    client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    return client


@pytest.fixture
def company(db):
    from crm.models import Company

    return Company.objects.create(name="Globex", industry="Legal tech", size="medium")


@pytest.fixture
def deal(company):
    from crm.models import Deal

    return Deal.objects.create(title="Platform licence", company=company, amount=10000)
