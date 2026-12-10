import factory
from factory.django import DjangoModelFactory

from apps.accounts.models import User
from apps.tenants.constants import InvitationStatus, MembershipStatus, TenantStatus
from apps.tenants.models import Tenant, TenantDomain, TenantInvitation, TenantMembership, TenantQuota, TenantSettings


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
        django_get_or_create = ("email",)

    email = factory.Sequence(lambda n: f"user{n}@test.local")
    username = factory.Sequence(lambda n: f"user_{n}")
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

    slug = factory.Sequence(lambda n: f"tenant-{n}")
    name = factory.Faker("company")
    owner = factory.SubFactory(UserFactory)
    status = TenantStatus.ACTIVE
    country = "KE"
    currency = "KES"
    timezone = "Africa/Nairobi"


class TenantSettingsFactory(DjangoModelFactory):
    class Meta:
        model = TenantSettings

    tenant = factory.SubFactory(TenantFactory)


class TenantMembershipFactory(DjangoModelFactory):
    class Meta:
        model = TenantMembership

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    role = "sales_representative"
    status = MembershipStatus.ACTIVE
    is_active = True


class TenantInvitationFactory(DjangoModelFactory):
    class Meta:
        model = TenantInvitation

    tenant = factory.SubFactory(TenantFactory)
    email = factory.Sequence(lambda n: f"invitee{n}@test.local")
    role = "sales_representative"
    token_hash = factory.Sequence(lambda n: f"hash-{n:064d}")
    status = InvitationStatus.PENDING
    expires_at = factory.Faker("future_datetime", end_date="+30d")


class TenantDomainFactory(DjangoModelFactory):
    class Meta:
        model = TenantDomain

    tenant = factory.SubFactory(TenantFactory)
    hostname = factory.Sequence(lambda n: f"tenant-{n}.example.com")
    verification_token = factory.Sequence(lambda n: f"{n:032d}")
    status = "pending"
    is_primary = False


class TenantQuotaFactory(DjangoModelFactory):
    class Meta:
        model = TenantQuota

    tenant = factory.SubFactory(TenantFactory)
    key = "users"
    limit = 25
    used = 0