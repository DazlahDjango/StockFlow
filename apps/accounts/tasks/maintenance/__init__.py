from apps.accounts.tasks.maintenance.lockout_expiry import beat_schedule as lockout_schedule
from apps.accounts.tasks.maintenance.lockout_expiry import unlock_expired_lockouts
from apps.accounts.tasks.maintenance.mfa_health import beat_schedule as mfa_schedule
from apps.accounts.tasks.maintenance.mfa_health import flag_stale_mfa_devices


def beat_schedule():
    schedule = {}
    schedule.update(lockout_schedule())
    schedule.update(mfa_schedule())
    return schedule


__all__ = [
    "beat_schedule",
    "flag_stale_mfa_devices",
    "unlock_expired_lockouts",
]