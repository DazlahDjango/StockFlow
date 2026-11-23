from apps.accounts.tasks import email, cleanup, maintenance


def beat_schedule():
    schedule = {}
    schedule.update(email.beat_schedule())
    schedule.update(cleanup.beat_schedule())
    schedule.update(maintenance.beat_schedule())
    return schedule


__all__ = [
    "beat_schedule",
    "cleanup",
    "email",
    "maintenance",
]