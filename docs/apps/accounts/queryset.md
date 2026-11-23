Notes on the design
base.py is the load-bearing file. BaseQuerySet gives universal helpers (by_id, created_since, newest_first), SoftDeleteQuerySet adds alive/deleted/soft_delete/restore, and TenantScopedQuerySet adds fail-closed for_tenant. Every other file inherits exactly one of these based on its model's base class.

UserQuerySet inherits SoftDeleteQuerySet, not TenantScopedQuerySet. User is not tenant-scoped (users exist across tenants). It has a for_tenant() method that queries via tenant_memberships__tenant — the correct cross-tenant lookup.

for_tenant(None) returns .none() everywhere. This is the fail-closed invariant from your architecture doc. Never trusts a missing tenant.

for_tenant_id(None) also returns .none(). Symmetric with for_tenant.

active() is intentionally duplicated per-queryset. In UserQuerySet it means is_active AND not deleted. In SessionQuerySet it means status=ACTIVE AND not expired. In APIKeyQuerySet it means status=ACTIVE AND not expired. This is domain-correct, not redundancy.

APIKeyQuerySet.active() and usable() use union() — note that union() in Django does not preserve queryset method chaining cleanly, so usable() on top of active() is a bit awkward. If you prefer a simpler single-filter implementation, I can revise active() to filter(status=ACTIVE, is_deleted=False).filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now)) — cleaner and no union(). Say the word and I'll patch it.

SessionQuerySet.idle_expired() is currently a placeholder — it uses timedelta(seconds=0) which is meaningless. This needs the SESSION_IDLE_TIMEOUT constant from apps/accounts/constants.py. Let me know if you want me to import it directly, or if you'd rather pass the timeout as a parameter from the service layer (my preference — keeps querysets stateless).

MFADeviceQuerySet and PermissionQuerySet inherit TenantScopedQuerySet because both models inherit TenantScopedModel. If you decide Permission is global (non-tenant-scoped), change its inheritance to SoftDeleteQuerySet and drop for_tenant usage.

LoginAttemptQuerySet inherits SoftDeleteQuerySet, not TenantScopedQuerySet — login attempts happen before tenant resolution (a user logging in hasn't selected a tenant yet). Tenant linkage, if needed, is via the user FK. If you want tenant-scoped login attempts, say so and I'll switch it.

PasswordHistoryQuerySet.for_cleanup imports timezone locally — technically correct but you may prefer module-level import. I kept it local to match your "no stray imports at top" preference; easy to hoist if you want.
