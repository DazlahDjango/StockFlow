import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("stockflow")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

from apps.tenants.celery import BEAT_SCHEDULE as TENANTS_BEAT_SCHEDULE
from apps.inventory.celery import BEAT_SCHEDULE as INVENTORY_BEAT_SCHEDULE
from apps.inventory.celery import TASK_ROUTES as INVENTORY_TASK_ROUTES
from apps.catalog.celery import BEAT_SCHEDULE as CATALOG_BEAT_SCHEDULE
from apps.catalog.celery import TASK_ROUTES as CATALOG_TASK_ROUTES
from apps.procurement.celery import BEAT_SCHEDULE as PROCUREMENT_BEAT_SCHEDULE
from apps.procurement.celery import TASK_ROUTES as PROCUREMENT_TASK_ROUTES
from apps.suppliers.celery import BEAT_SCHEDULE as SUPPLIERS_BEAT_SCHEDULE
from apps.suppliers.celery import TASK_ROUTES as SUPPLIERS_TASK_ROUTES
from apps.reporting.celery import BEAT_SCHEDULE as REPORTING_BEAT_SCHEDULE
from apps.reporting.celery import TASK_ROUTES as REPORTING_TASK_ROUTES
from apps.configs.celery import BEAT_SCHEDULE as CONFIGS_BEAT_SCHEDULE
from apps.configs.celery import TASK_ROUTES as CONFIGS_TASK_ROUTES

existing_beat = getattr(app.conf, "beat_schedule", None) or {}
app.conf.beat_schedule = {
    **existing_beat,
    **TENANTS_BEAT_SCHEDULE,
    **INVENTORY_BEAT_SCHEDULE,
    **CATALOG_BEAT_SCHEDULE,
    **PROCUREMENT_BEAT_SCHEDULE,
    **SUPPLIERS_BEAT_SCHEDULE,
    **REPORTING_BEAT_SCHEDULE,
    **CONFIGS_BEAT_SCHEDULE,
}

existing_routes = getattr(app.conf, "task_routes", None) or {}
app.conf.task_routes = {
    **existing_routes,
    **INVENTORY_TASK_ROUTES,
    **CATALOG_TASK_ROUTES,
    **PROCUREMENT_TASK_ROUTES,
    **SUPPLIERS_TASK_ROUTES,
    **REPORTING_TASK_ROUTES,
    **CONFIGS_TASK_ROUTES,
}