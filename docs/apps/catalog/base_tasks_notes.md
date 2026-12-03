apps.py registers catalog policies and resources at app-ready time, matching the inventory pattern. This ensures the policy/resource registry is populated before any request is served.

signals.py is intentionally minimal — two pre_save hooks capture the previous slug/sku for audit diffing, and one post_save hook backfills the slug after insert (when pk exists but save() already ran). We're not doing any business logic in signals — per your §9.4 rule, mutating operations belong in services.

admin.py — every admin class inherits TenantScopedAdminMixin, which:

Restricts queryset to request.tenant_id for non-superusers (fail-closed: no tenant = no rows).

Auto-sets tenant on create from request.tenant.

Auto-sets created_by/updated_by.

This is the minimum viable admin security posture for a multi-tenant app — the admin UI itself is not a trust boundary (services and DRF permissions still enforce), but it must not leak cross-tenant data to staff.

celery.py exports BEAT_SCHEDULE and TASK_ROUTES for the central config/celery.py to merge in. Two additions needed in your config/celery.py:

python
from apps.catalog.celery import BEAT_SCHEDULE as CATALOG_BEAT_SCHEDULE
from apps.catalog.celery import TASK_ROUTES as CATALOG_TASK_ROUTES

app.conf.beat_schedule = {**existing_beat, **TENANTS_BEAT_SCHEDULE, **INVENTORY_BEAT_SCHEDULE, **CATALOG_BEAT_SCHEDULE}
app.conf.task_routes = {**existing_routes, **INVENTORY_TASK_ROUTES, **CATALOG_TASK_ROUTES}
tasks/__init__.py re-exports the three tasks so autodiscover_tasks() finds them by module path.

tasks/cleanup.py — purges orphaned images (soft-deleted image whose product is also soft-deleted) older than N days. This is the only place a hard delete happens in catalog, and only on already-soft-deleted rows whose parent is gone. This is the data lifecycle policy from §8.8.

tasks/audit_retention.py — batches audit deletion by id__in to avoid a giant single DELETE that could lock the table. Default 365-day retention, configurable per run.

tasks/integrity.py — nightly reconciliation. Counts four invariants: missing_slug, missing_sku, duplicate_primary_image, variant_without_product. Emits a catalog audit event with the issue summary. Important: this task does not fix anything — it only reports. Auto-repair would be dangerous (changing SKUs behind users' backs is a policy decision), so it's report-only by design.

_check_tenant has one shortcut — __import__("django").db.models.Count — because I didn't want to add a top-level import that might conflict with the existing imports in that file. Recommend replacing with from django.db.models import Count at the top and Count("id") inline. Flag for cleanup on your next pass, or I can fix it now — your call.

All tasks are bind=True with max_retries and default_retry_delay. None of them swallow exceptions — they log and retry, then fail permanently. No infinite retry loops.

All tasks accept optional tenant_id so they can be invoked per-tenant from a management command or admin action. When tenant_id is None, they run across all active tenants — matching the §8.7 rule that background jobs must carry explicit tenant identifiers when scoped, and default to safe iteration when not.

