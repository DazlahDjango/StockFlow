Notes on what I deliberately did not put here
No exceptions.py import — validation raises django.core.exceptions.ValidationError (standard Django contract). Your service-layer exceptions.py will wrap these into domain exceptions later; keeping validators pure means they work in model fields, serializers, and form fields without coupling.

No password hashing / no JWT logic — that belongs in services/auth/.

No AuditAction import — audit constants live in apps.common; accounts constants stay accounts-local. When we build services/audit/account_audit.py, it will map to AuditAction there.

validate_email returns normalized (lowercased, stripped) value — so callers get a clean value back. This matters because you'll want it consistent between registration, login, and invitation flows.

validate_password_strength is intentionally strict — it enforces composition (upper/lower/digit/special/no-whitespace). This is deliberately stronger than Django's default AUTH_PASSWORD_VALIDATORS because StockFlow is a multi-tenant business system where credential compromise is tenant-wide. You can relax via a TenantSettings flag later, but the baseline is firm.

validate_no_null_bytes — cheap, prevents a class of injection and DB-driver issues.

validate_safe_url — needed for OAuth redirect URIs and SAML ACS URLs in services/sso/. Placed here so it's available before SSO services exist.
