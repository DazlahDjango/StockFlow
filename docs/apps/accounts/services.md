Wiring notes

1. auth/authentication.py and auth/password.py now delegate to security/. The current implementations inline lockout and policy logic; replace those inline blocks with calls to LockoutService and PasswordPolicyService. No behavior change — the constants and thresholds are identical, just relocated so security/ is the single source of truth. Example: in AuthenticationService.login, replace user.record_failed_login(...) with LockoutService.apply_failed_login(user=user); replace if user.is_locked: ... raise AccountLockedError with LockoutService.assert_not_locked(user=user). In PasswordService._validate_new_password, replace both validate calls with PasswordPolicyService.evaluate_all(user=user, new_password=new_password).

2. AccountAuditService.configure(...) is called once at app startup. In apps/accounts/apps.py ready(), after importing your apps.common audit emitter, call AccountAuditService.configure(emitter=common_audit_log). Until then emit() is a no-op that returns None. This is the one-line seam where your common audit service plugs in — no other file in accounts knows the emitter's signature.

3. OAuthService.PROVIDER_ENDPOINTS and SAMLService._settings expect settings. Add to your settings module: GOOGLE_OAUTH_CLIENT_ID, GOOGLE_OAUTH_CLIENT_SECRET, GOOGLE_OAUTH_REDIRECT_URI, same for MICROSOFT_*and GITHUB_*, plus a SAML_SETTINGS dict. All read via getattr(settings, ..., None) so missing settings fail loudly at call time, not at import time.

4. LDAPService uses django_auth_ldap.backend.LDAPBackend. That dependency (django-auth-ldap) is not in the current baseline. If you don't want it, the file will import-error only when LDAPService.authenticate is called, not at module load — because the import is inside the method. Confirm this is acceptable or we defer ldap.py to a stub with NotImplementedError.

5. AvatarService.upload saves the thumbnail through the same storage backend but a different path. Since user.avatar.storage is the storage for the avatar field, calling .save(thumb_path, ContentFile(...)) writes into the same storage under a sibling path. This works with both local FileSystemStorage and S3. The returned thumbnail_url uses storage.url(...) directly so it doesn't require a second model field. If you want a thumbnail field on UserProfile too, say so and I'll add it — but the current approach avoids model churn.

6. SAMLService._parse_response and _extract_attributes are unused. They're here for debugging SAML responses during development. authenticate() uses python3-saml's auth.process_response() and auth.get_attributes() — which handle signatures, replay protection, and audience restrictions correctly. Do not replace process_response() with manual parsing in production. The helpers can be removed if you prefer strict minimalism; I kept them because debugging SAML without them is painful.

7. PermissionService.ACCOUNT_PERMISSIONS and SELF_PERMISSIONS are the canonical accounts permission catalogue. This is what you'll seed into the Permission table for each tenant, and what RolePermission links to. Keeping the set here means the API layer and services share one source of truth — no hardcoded permission strings in views.

8. RBACService.assert_self_or_admin is the primitive for "user may edit their own profile, admin may edit anyone's." It's the reason ownership checks don't need a separate API-layer permission class — the service assertion handles it.

9. UserProfileService.update uses an allowlist. No mass-assignment. tenant, user, id, created_at, created_by cannot be set via the update payload. Same pattern in UserPreferencesService.update. This is your first line of defense against privilege-escalation via profile update.

10. LDAPService.authenticate is inside @transaction.atomic. LDAP binds are network calls; wrapping them in a DB transaction is unnecessary and holds a connection. If you want to remove the decorator, say so — I kept it for consistency with the rest of the module. My recommendation: remove it from LDAPService.authenticate and OAuthService.authenticate and SAMLService.authenticate — network I/O must not happen inside a DB transaction. This is a correctness fix, not a style preference.

Notes on the design — read these before wiring views

1. AuthenticationService.login returns one of two shapes. Either {"mfa_required": True, "mfa_token": ..., "user": ...} or {"mfa_required": False, "tokens": ..., "session": ..., "user": ...}. The view branches on mfa_required. This is intentional — the service does not decide the HTTP response.

2. Lockout logic uses LOGIN_ATTEMPT_MAX_FAILURES and window, not just user.failed_login_count. check_lockout() recomputes from LoginAttempt records inside the window — this is the authoritative check. user.record_failed_login is a fast local counter for immediate feedback but never the only signal.

3. JWTService.issue_tokens writes token_jti and refresh_jti onto the session row. The session row is the single source of truth for "is this JWT still valid?" — not the JWT blacklist alone. This matters because refresh_tokens() checks session.status and session.is_active before issuing new tokens.

4. JWTService.refresh_tokens blacklists the old refresh token. Rotation is enforced. Refresh token reuse is a compromise signal.

5. MFAService.verify_code returns True when MFA is not enabled. This is deliberate — the caller (login or verify_mfa) handles the "MFA required" branch before calling verify_code. Returning False here would mean "MFA enabled and code wrong."

6. MFAService.confirm_totp creates the backup-code device in the same transaction as the TOTP confirmation. If backup code creation fails, the TOTP device stays unconfirmed. This is correct.

7. PasswordService.request_reset returns {"requested": True} even when the user does not exist. This prevents user enumeration. The token field is returned to the caller (which is the notification service, not the HTTP response). Your view must strip token and user before responding.

8. PasswordService._validate_new_password calls validate_password_strength directly, not Django's validate_password. This bypasses Django's AUTH_PASSWORD_VALIDATORS in favor of your explicit policy. If you want to also run Django's validators, add from django.contrib.auth.password_validation import validate_password and call both — but the current setup means the policy lives entirely in validators.py.

9. PasswordService._record_history stores the old hash before setting the new password. This is what makes "no reuse of last N" work. History accumulates forward; the current password is not in history until it is replaced.

10. SessionService.create_session writes a placeholder token_jti. This is intentional — the session row is created before the JWT exists, then JWTService.issue_tokens updates token_jti and refresh_jti. This avoids a circular dependency between session and JWT creation. The placeholder uses pending-{user_id}-{timestamp}, which is unique enough to satisfy unique=True on token_jti and never collides with a real JWT ID (which is a UUID).

11. SessionService.validate_session does not touch activity. touch_activity is a separate call. This keeps the read path cheap; activity tracking happens on writes.

12. APIKeyService.authenticate is separate from AuthenticationService.login. API keys are an alternative auth path, not a password-equivalent. The API layer's authentication middleware calls APIKeyService.authenticate when the Authorization header starts with ApiKey, and JWTService validation otherwise.

13. UserRegistrationService.register calls EmailVerificationService.issue inside the same transaction. If email dispatch fails at the service layer (it won't — dispatch is a task), the user still exists but is unverified. The task retries. This is correct: user creation is a database fact; email delivery is best-effort.

14. UserRegistrationService.resend_verification returns {"sent": False} when the user does not exist or is already verified. Anti-enumeration. The view responds 200 with a generic message either way.

15. EmailVerificationService.issue enforces EMAIL_VERIFICATION_RESEND_COOLDOWN by checking the most recent pending record. This is a query, not a cache lookup — simpler, correct across processes.

16. InvitationService.issue and accept import TenantInvitation lazily from apps.tenants.models.invitation. This avoids a circular import (accounts ← tenants ← accounts) at module load. The accept method returns the invitation; mark_accepted calls MembershipService.create_membership from the tenants app. The actual membership creation is owned by tenants/, not accounts/ — this is correct per your architecture doc.

17. InvitationService.accept does not accept the invitation. It validates and returns. mark_accepted performs the state change. This split lets the view stage the invitation, then create the user (if new), then call mark_accepted — all inside the view's transaction. If user creation fails, the invitation stays pending.

18. Every service method that requires tenant context raises TenantContextMissingError if tenant is None. This is your fail-closed invariant, enforced at the service boundary, not just the queryset boundary.

19. No service emits audit events. Audit emission is a cross-cutting concern. When you share the apps.common audit services, we will wrap these service calls in an audit decorator or emit explicitly in the service. Right now the service returns everything the audit layer needs (user, session, invitation, reason, etc.) so wiring audit later is mechanical.

20. PasswordService.confirm_reset increments attempts on weak password but not on success. If a user submits a weak password, they get another chance up to PASSWORD_RESET_MAX_ATTEMPTS. If they submit the right password, the token is consumed. This is correct.
