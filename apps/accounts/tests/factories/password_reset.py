import factory
from factory.django import DjangoModelFactory
from django.utils import timezone

from apps.accounts.constants import PasswordResetStatus
from apps.accounts.models import PasswordReset
from .user import UserFactory


class PasswordResetFactory(DjangoModelFactory):
    class Meta:
        model = PasswordReset

    user = factory.SubFactory(UserFactory)
    email = factory.LazyAttribute(lambda o: o.user.email)
    token_hash = factory.Sequence(lambda n: f"test-reset-hash-{n}")
    status = PasswordResetStatus.PENDING
    expires_at = factory.LazyFunction(lambda: timezone.now() + timezone.timedelta(hours=1))