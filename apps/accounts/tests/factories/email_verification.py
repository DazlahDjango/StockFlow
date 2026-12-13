import factory
from factory.django import DjangoModelFactory
from django.utils import timezone

from apps.accounts.constants import VerificationStatus
from apps.accounts.models import EmailVerification
from .user import UserFactory


class EmailVerificationFactory(DjangoModelFactory):
    class Meta:
        model = EmailVerification

    user = factory.SubFactory(UserFactory)
    email = factory.LazyAttribute(lambda o: o.user.email)
    token_hash = factory.Sequence(lambda n: f"test-verification-hash-{n}")
    status = VerificationStatus.PENDING
    expires_at = factory.LazyFunction(lambda: timezone.now() + timezone.timedelta(hours=24))