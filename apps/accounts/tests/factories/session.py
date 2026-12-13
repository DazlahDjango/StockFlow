import factory
from factory.django import DjangoModelFactory
from django.utils import timezone

from apps.accounts.constants import SessionStatus
from apps.accounts.models import Session
from .user import UserFactory


class SessionFactory(DjangoModelFactory):
    class Meta:
        model = Session

    tenant = factory.SubFactory("apps.tenants.tests.factories.TenantFactory")
    user = factory.SubFactory(UserFactory)
    token_jti = factory.Sequence(lambda n: f"test-jti-{n}")
    status = SessionStatus.ACTIVE
    device_id = "test-device"
    ip_address = "127.0.0.1"
    issued_at = factory.LazyFunction(timezone.now)
    last_activity_at = factory.LazyFunction(timezone.now)
    expires_at = factory.LazyFunction(lambda: timezone.now() + timezone.timedelta(days=7))