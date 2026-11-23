Notes on the design
User inherits AbstractBaseUser, PermissionsMixin, TimeStampedModel, SoftDeleteModel — not TenantScopedModel. Correct: users exist before tenants and span tenants. The for_tenant() lookup on UserQuerySet goes through tenant_memberships__tenant, which lives in your tenants app.

User.objects and User.all_objects are both UserManager. They're identical because UserManager.get_queryset() already calls .alive(). This means all_objects on User does not bypass soft-delete — which is arguably wrong. Two options:

(A) Add AllObjectsUserManager to managers/user.py that does not filter alive(), and wire all_objects to it. Cleaner, matches common pattern.

(B) Keep as-is and accept that soft-deleted users are invisible everywhere (admin must use .with_deleted()).

I recommend (A) — it matches apps.common.models.soft_delete.SoftDeleteModel where objects = SoftDeleteManager() and all_objects = AllObjectsManager(). Right now User deviates from that pattern. Confirm and I'll patch managers/user.py + models/user.py.

RolePermission is a plain models.Model, not TenantScopedModel — it's a through table linking two tenant-scoped models. Tenant isolation is inherited via both FKs. Adding tenant would be redundant and could get out of sync.

Role and Permission unique constraints use condition=Q(is_deleted=False) — partial unique indexes. This allows a deleted role with code "manager" to coexist with a new "manager" role in the same tenant. Correct for soft-delete models.

Session uses on_delete=models.CASCADE on user — sessions die with the user. This is correct: sessions have no meaning without an owner. Same for MFADevice, PasswordHistory, EmailVerification, PasswordReset, APIKey.

LoginAttempt.user uses on_delete=models.SET_NULL — attempts must survive user deletion for security forensics. Good for audit trails.

UserProfile, UserPreferences use OneToOneField(..., on_delete=CASCADE) — one-to-one with user, dies with user.

MFADevice.backup_codes is JSONField(default=list) — stores hashed backup codes as a list of strings. Hashing happens in services/auth/mfa.py. Model stays dumb.

Session.token_jti is unique=True — a JWT's JTI must be globally unique. This is the DB-level guarantee.

APIKey.key_hash is unique=True — hash collision would be catastrophic, so DB enforces it.

UserManager.REQUIRED_FIELDS = ["username"] — createsuperuser will prompt for username. If you'd rather derive username automatically from email, we can override create_superuser to auto-generate it. Your call — currently it prompts.

User.mark_email_verified, record_login, record_failed_login, unlock, touch_activity — small model methods. These are not business logic; they are state transitions on a single row. Business orchestration (lockout policy, email sending, audit emission) lives in services. This boundary is deliberate: models own their own state; services own cross-model workflows.

One thing I need to flag
TimeStampedModel (from your common app) already defines created_by and updated_by FKs pointing at settings.AUTH_USER_MODEL. That means User itself has created_by / updated_by pointing at User. This creates a self-referential FK on the User table. It works, but:

Migrations will be fine.

createsuperuser will leave created_by=NULL — acceptable.

You may want to set created_by = self on first user creation for audit clarity. Do you want a post_save signal to backfill created_by = self on the first save if null? My recommendation: no, leave null. It's honest.

Handoff checkpoint before services/
Confirm or correct:

User.all_objects — patch to AllObjectsUserManager (recommended), or keep UserManager?

createsuperuser — prompt for username, or auto-derive from email?

Role.user_type field — keep it, or is role-vs-user-type mapping handled elsewhere? I added it because platform vs tenant roles have different permission sets, but your architecture doc doesn't pin this. If tenants/ already owns the role-type distinction, drop this field.

Permission is tenant-scoped — but system permissions (e.g. inventory.stock.adjust) are conceptually global. Right now every tenant gets its own copy. Alternative: system permissions live with tenant=NULL in a single shared row, custom permissions are tenant-scoped. Which model do you want?
