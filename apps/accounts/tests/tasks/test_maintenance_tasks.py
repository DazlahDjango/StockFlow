import pytest
from datetime import timedelta
from django.utils import timezone

from apps.accounts.constants import UserStatus
from apps.accounts.models import User
from apps.accounts.tasks.maintenance.lockout_expiry import unlock_expired_lockouts
from apps.accounts.tasks.maintenance.mfa_health import flag_stale_mfa_devices
from apps.accounts.tests.factories import UserFactory, MFADeviceFactory

pytestmark = pytest.mark.django_db


class TestLockoutExpiry:
    def test_unlocks_expired_lockouts(self):
        user = UserFactory(
            status=UserStatus.LOCKED,
            failed_login_count=5,
            locked_until=timezone.now() - timedelta(minutes=1),
        )
        result = unlock_expired_lockouts.apply().get()
        user.refresh_from_db()
        assert user.status == UserStatus.ACTIVE
        assert user.locked_until is None
        assert user.failed_login_count == 0
        assert result["unlocked"] >= 1


class TestMFAHealth:
    def test_flags_stale_devices(self, tenant):
        user = UserFactory()
        stale = MFADeviceFactory(tenant=tenant, user=user)
        stale.last_used_at = timezone.now() - timedelta(days=200)
        stale.save()
        result = flag_stale_mfa_devices.apply(kwargs={"tenant_id": str(tenant.id)}).get()
        assert str(stale.id) in result["stale_device_ids"]