Notes on the design

1. access/ is zero-dependency on models, querysets, or the ORM. It imports only from exceptions.py, services/authorization/rbac.py, and stdlib. This is intentional — access/ is a pure permission-decision layer. It can be imported, tested, and reasoned about without a database.

2. Actor is frozen. Request identity must not be mutable after resolution. If a request needs a different actor (e.g. impersonation, break-glass), that is a different Actor instance and a different audit event. This is a security invariant.

3. ActorResolver is dual-keyed. It looks for an already-attached Actor first (set by middleware), then falls back to constructing from AccessContext. This lets middleware either pass a pre-built Actor (fast path) or just attach the AccessContext and let the resolver finalize it. Both paths land in the same place.

4. Policy is declarative. Each policy declares its own requirements: permissions, roles, ownership, admin flags. Assertions.assert_policy walks them in order from most-privileged (superuser bypass) to most-restrictive. No implicit ordering leaks — the check order is fixed and auditable.

5. allow_superuser_bypass=True by default. Platform admins and superusers bypass permission checks but not audit. The audit event still records the actor and the action. This is the right trade-off: operational efficiency for admins, full traceability for compliance.

6. allow_self on Policy. This is what lets a user edit their own profile without having account.profile.edit as a role-granted permission. Self-scope is a capability in its own right, not a permission grant. This avoids the common bug where "regular users can't change their own password because no one granted them the permission."

7. Assertions.assert_policy takes target_user_id. When allow_self is set on the policy, self-access bypasses the permission requirement, but only for the acting user's own resources. This is the primary defense against horizontal privilege escalation (user A editing user B's profile).

8. ResourceRegistry is the canonical map from resource type to isolation properties. Every model in accounts/ is registered here. When a new model is added, it must be registered — otherwise assert_resource_exists fails closed. This is the mechanical enforcement of the architecture doc's "tenant isolation is a release-blocking property" rule.

9. ResourceRegistry and PolicyRegistry are class-level dicts. They're populated at import time via register(...) calls at module bottom. No AppConfig.ready() needed — imports are deterministic and idempotent. If a future refactor wants dynamic registration, clear() exists for tests.

10. Assertions.assert_account_resource_owner covers the four owner-scoped types (USER, USER_PROFILE, USER_PREFERENCES, API_KEY). SESSION, MFA_DEVICE, LOGIN_ATTEMPT, PASSWORD_HISTORY, EMAIL_VERIFICATION, PASSWORD_RESET are also owner-scoped but reached via actor-scoped service methods, not direct resource lookups. If you want them covered by the same assertion, add them to the allowlist — but currently they flow through Assertions.assert_self_or_admin instead.

11. auth_method on Actor distinguishes jwt, api_key, sso_oauth, sso_saml, sso_ldap, system. Audit records this so you can answer "was this action performed by a human using a UI session, or by a machine using an API key?" — a question that comes up in every compliance review.

12. No tenant-membership fetching anywhere in access/. Actor.tenant_id and Actor.membership_id come from middleware, which gets them from tenants/. access/ trusts them because the middleware wrote them, and the middleware only writes them after tenants/ has validated membership. The trust boundary is: middleware → access is trusted; access → services is asserted.

13. Actor.to_access_context() produces a fresh AccessContext every call. Small allocation cost, but it means RBACService and PermissionService can be called from anywhere in access/ without shared mutable state. No caching at this layer — caching belongs in the API layer or a per-request cache, not in the access primitives.

14. No register(...) calls for LOGIN_ATTEMPT on ResourceRegistry default audited=True. Login attempts are the audit for auth. Emitting an AuditEvent for every login attempt would double the write volume. If you want the registry to mark LOGIN_ATTEMPT as audited=False, that's a one-line change — but I recommend leaving it as audited=True and simply never wiring an audit hook to login-attempt recording in the API layer, since login attempts are the record.
