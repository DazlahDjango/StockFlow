import factory
from factory.django import DjangoModelFactory

from apps.accounts.models import Role


class RoleFactory(DjangoModelFactory):
    class Meta:
        model = Role

    tenant = factory.SubFactory("apps.tenants.tests.factories.TenantFactory")
    code = factory.Sequence(lambda n: f"role_{n}")
    name = factory.Sequence(lambda n: f"Role {n}")
    description = "A custom role for testing"
    user_type = "tenant"
    is_system = False
    is_default = False
    is_active = True