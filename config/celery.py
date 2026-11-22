import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("stockflow")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


from apps.tenants.celery import BEAT_SCHEDULE as TENANTS_BEAT_SCHEDULE
existing = getattr(app.conf, "beat_schedule", None) or {}
app.conf.beat_schedule = {**existing, **TENANTS_BEAT_SCHEDULE}