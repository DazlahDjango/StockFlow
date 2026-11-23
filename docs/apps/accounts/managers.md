Notes on the design
base.py is three managers, not one. BaseManager, SoftDeleteManager, AllObjectsManager, TenantScopedManager are distinct because:

SoftDeleteManager auto-filters alive() — this is what objects should be on every soft-delete model.

AllObjectsManager does not filter — this is what all_objects should be. Required for admin, audit, and cleanup tasks.

TenantScopedManager auto-filters both alive() and expects for_tenant() calls — but it does not auto-scope by tenant (that would be unsafe without tenant context). Tenant scoping is still explicit via for_tenant(), preserving the fail-closed invariant.

BaseManager is for models that are neither soft-deleted nor tenant-scoped.

UserManager extends BaseUserManager, not your base manager. Django's BaseUserManager provides normalize_email, get_by_natural_key, and use_in_migrations. Overriding get_queryset() to call .alive() preserves soft-delete behavior for User.objects. The from_queryset(UserQuerySet) mixin gives you all the queryset helpers directly on the manager (User.objects.by_email(...), User.objects.for_tenant(...)). This is the correct combination.

UserManager.get_by_natural_key uses email__iexact — matches the custom user model's email-oriented auth. This is required for authenticate() to work correctly in the service layer later.

All tenant-scoped managers expose for_tenant as a delegation, not auto-scoping. This is deliberate: auto-scoping at manager level would require thread-local tenant context, which is fragile and fails silently if the middleware didn't run. Explicit for_tenant(tenant) keeps the fail-closed invariant auditable.

LoginAttemptManager and PasswordHistoryManager inherit SoftDeleteManager — they are not tenant-scoped (login attempts happen before tenant selection; password history is user-scoped across all tenants).

AllObjectsManager is exported so models can wire all_objects = AllObjectsManager(). This matches the pattern in your apps.common.models.soft_delete.SoftDeleteModel — good consistency.

No for_tenant_id on most managers. I only exposed it on UserManager (because User is not tenant-scoped, so cross-tenant lookup by id needs to be explicit) and left the rest using for_tenant(tenant). If you want for_tenant_id everywhere, say so — but passing the full tenant object is safer (forces a DB fetch, prevents stale ids).

SessionManager and MFADeviceManager do NOT auto-filter by tenant. Since both inherit TenantScopedManager, their get_queryset() already calls .alive(). Tenant filtering is explicit via for_tenant(). This preserves the invariant that a queryset with no tenant context returns records from all tenants — which is dangerous, but the middleware + service layer must always call for_tenant() before returning data. This is the one place where I want your explicit confirmation:

Should TenantScopedManager.get_queryset() return .none() until for_tenant() is called? If yes, the manager enforces the fail-closed invariant at the manager level, not just the queryset level. That's stronger but means admin/debug code must use all_objects (which already exists in common). My recommendation: yes, enforce it at manager level. But it changes behavior significantly, so I want your call before proceeding to models.
