from django.utils import timezone

from apps.accounts.constants import UserStatus
from apps.accounts.models.user import User
from apps.accounts.tasks.base import tenant_task


def beat_schedule():
    return {"accounts.maintenance.lockout_expiry": {"task": "accounts.maintenance.unlock_expired_lockouts", "schedule": 300.0}}


@tenant_task(name="accounts.maintenance.unlock_expired_lockouts", max_retries=1, default_retry_delay=60)
def unlock_expired_lockouts(self, tenant_id=None):
    now = timezone.now()
    users = User.objects.filter(status=UserStatus.LOCKED, locked_until__lte=now).all()
    unlocked = 0
    for user in users:
        user.unlock()
        unlocked += 1
    return {"tenant_id": str(tenant_id), "unlocked": unlocked}