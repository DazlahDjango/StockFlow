# apps/reporting/tests/factories/tenancy.py
import factory
from factory.django import DjangoModelFactory

from apps.accounts.models import User
from apps.tenants.models import Tenant, TenantMembership

__all__ = ["UserFactory", "TenantFactory", "TenantMembershipFactory"]


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
        django_get_or_create = ("email",)

    email = factory.Sequence(lambda n: f"reporting-user{n}@test.local")
    username = factory.Sequence(lambda n: f"reporting_user_{n}")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    is_active = True
    is_email_verified = True

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        password = kwargs.pop("password", None)
        user = model_class(*args, **kwargs)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user


class TenantFactory(DjangoModelFactory):
    class Meta:
        model = Tenant

    slug = factory.Sequence(lambda n: f"reporting-tenant-{n}")
    name = factory.Faker("company")
    owner = factory.SubFactory(UserFactory)
    status = "active"
    country = "KE"
    currency = "KES"
    timezone = "Africa/Nairobi"


class TenantMembershipFactory(DjangoModelFactory):
    class Meta:
        model = TenantMembership

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    role = "tenant_admin"
    status = "active"
    is_active = True