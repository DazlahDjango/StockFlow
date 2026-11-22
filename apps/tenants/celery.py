from celery.schedules import crontab

from apps.tenants.tasks import expire_pending_invitations, purge_archived_tenants, recalculate_all_quotas, recalculate_tenant_quota


TASKS = (expire_pending_invitations, purge_archived_tenants, recalculate_all_quotas, recalculate_tenant_quota)


BEAT_SCHEDULE = {
    "tenants.expire-pending-invitations": {
        "task": "apps.tenants.tasks.invitations.expire_pending_invitations",
        "schedule": crontab(minute="*/5"),
        "options": {"expires": 300},
    },
    "tenants.recalculate-all-quotas": {
        "task": "apps.tenants.tasks.quota_checks.recalculate_all_quotas",
        "schedule": crontab(hour=2, minute=0),
        "options": {"expires": 3600},
    },
    "tenants.purge-archived-tenants": {
        "task": "apps.tenants.tasks.cleanup.purge_archived_tenants",
        "schedule": crontab(hour=3, minute=0, day_of_week=0),
        "options": {"expires": 7200},
    },
}