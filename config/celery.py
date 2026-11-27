import os

from celery import Celery

from apps.tenants.celery import BEAT_SCHEDULE as TENANTS_BEAT_SCHEDULE

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("stockflow")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

from apps.inventory.celery import BEAT_SCHEDULE as INVENTORY_BEAT_SCHEDULE
from apps.inventory.celery import TASK_ROUTES as INVENTORY_TASK_ROUTES

existing_beat = getattr(app.conf, "beat_schedule", None) or {}
app.conf.beat_schedule = {**existing_beat, **TENANTS_BEAT_SCHEDULE, **INVENTORY_BEAT_SCHEDULE}

existing_routes = getattr(app.conf, "task_routes", None) or {}
app.conf.task_routes = {**existing_routes, **INVENTORY_TASK_ROUTES}