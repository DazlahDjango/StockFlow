import factory
from factory.django import DjangoModelFactory

from apps.accounts.models import Permission


class PermissionFactory(DjangoModelFactory):
    class Meta:
        model = Permission

    tenant = factory.SubFactory("apps.tenants.tests.factories.TenantFactory")
    code = factory.Sequence(lambda n: f"test.permission_{n}")
    name = factory.Sequence(lambda n: f"Test Permission {n}")
    resource = "test"
    action = "read"
    is_system = False
    is_active = True