import factory
from factory.django import DjangoModelFactory

from apps.accounts.constants import MFAType
from apps.accounts.models import MFADevice
from .user import UserFactory


class MFADeviceFactory(DjangoModelFactory):
    class Meta:
        model = MFADevice

    tenant = factory.SubFactory("apps.tenants.tests.factories.TenantFactory")
    user = factory.SubFactory(UserFactory)
    mfa_type = MFAType.TOTP
    name = "Test Authenticator"
    is_primary = True
    is_active = True
    totp_secret = "JBSWY3DPEHPK3PXP"