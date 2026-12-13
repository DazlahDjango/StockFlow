import factory
from factory.django import DjangoModelFactory

from apps.accounts.constants import APIKeyStatus
from apps.accounts.models import APIKey
from .user import UserFactory


class APIKeyFactory(DjangoModelFactory):
    class Meta:
        model = APIKey

    tenant = factory.SubFactory("apps.tenants.tests.factories.TenantFactory")
    user = factory.SubFactory(UserFactory)
    name = "Test API Key"
    prefix = "testkey1"
    key_hash = factory.Sequence(lambda n: f"test-key-hash-{n}")
    status = APIKeyStatus.ACTIVE
    scopes = ["read"]