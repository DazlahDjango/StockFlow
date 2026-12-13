import re
import secrets
from unittest.mock import patch

from django.db import transaction

from apps.accounts.constants import UserType
from apps.accounts.models import User
from apps.accounts.services.registration import EmailVerificationService, UserRegistrationService
from apps.common.constants import UserRole
from apps.tenants.models import TenantMembership
from apps.tenants.services import accept_invite, change_role, invite_member, reactivate_member


MEMBER_FIXTURES = (
    (UserRole.SYSTEM_ADMIN, "Daniel", "Otieno"),
    (UserRole.OPERATIONS_MANAGER, "Peter", "Mwangi"),
    (UserRole.STOCK_CONTROLLER, "Asha", "Wanjiku"),
    (UserRole.WAREHOUSE_MANAGER, "David", "Kiptoo"),
    (UserRole.WAREHOUSE_STAFF, "Linet", "Njeri"),
    (UserRole.PROCUREMENT_OFFICER, "Brian", "Omondi"),
    (UserRole.SALES_REPRESENTATIVE, "Faith", "Mutua"),
    (UserRole.SALES_REPRESENTATIVE, "Kevin", "Ochieng"),
    (UserRole.FINANCE_STAFF, "Mary", "Chebet"),
    (UserRole.AUDITOR, "John", "Kamau"),
)


def _identity(tenant_slug, profile):
    tenant_suffix = re.sub(r"[^a-z0-9]", "", tenant_slug)[:10]
    username = f"{profile['first_name'].lower()}_{profile['last_name'].lower()}_{tenant_suffix}"
    return {
        "username": username,
        "email": f"{username}@example.test",
    }


def _register_and_verify(*, email, username, password, first_name, last_name):
    verification_details = {}
    issue_verification = EmailVerificationService.issue

    def issue_and_capture(*args, **kwargs):
        result = issue_verification(*args, **kwargs)
        verification_details.update(result)
        return result

    with patch("apps.accounts.tasks.email.verification.send_verification_email.delay"):
        with patch.object(
            EmailVerificationService,
            "issue",
            side_effect=issue_and_capture,
        ):
            result = UserRegistrationService.register(
                email=email,
                username=username,
                password=password,
                first_name=first_name,
                last_name=last_name,
                user_type=UserType.TENANT,
            )

    EmailVerificationService.confirm(token=verification_details["token"])
    user = result["user"]
    user.refresh_from_db()
    return user


@transaction.atomic
def ensure_seed_user(*, tenant_slug, profile, password):
    identity = _identity(tenant_slug, profile)
    user = User.all_objects.by_email(identity["email"]).first()
    if user is not None:
        if user.is_deleted:
            raise RuntimeError(f"Seed user '{identity['email']}' is soft-deleted.")
        if user.status != "active" or not user.is_email_verified:
            raise RuntimeError(
                f"Seed user '{identity['email']}' exists but is not active and verified."
            )
        return user

    return _register_and_verify(
        **identity,
        password=password,
        first_name=profile["first_name"],
        last_name=profile["last_name"],
    )


def seed_owner_user(*, tenant_slug, profile, password):
    return ensure_seed_user(tenant_slug=tenant_slug, profile=profile, password=password)


def _ensure_membership(*, actor, tenant, user, role):
    membership = TenantMembership.objects.for_tenant(tenant).filter(user=user).first()
    if membership is not None and membership.status != "removed":
        if not membership.is_active:
            reactivate_member(actor=actor, tenant=tenant, membership=membership)
        if membership.role != role:
            change_role(
                actor=actor,
                tenant=tenant,
                membership=membership,
                new_role=role,
            )
        return membership

    _, token = invite_member(
        actor=actor,
        tenant=tenant,
        email=user.email,
        role=role,
        raw_token=secrets.token_urlsafe(48),
    )
    return accept_invite(actor=user, raw_token=token)


@transaction.atomic
def seed_tenant_accounts(*, tenants, owners, password):
    users_by_tenant = {}
    for tenant in tenants:
        owner = owners[tenant.slug]
        tenant_users = []
        for role, first_name, last_name in MEMBER_FIXTURES:
            profile = {
                "first_name": first_name,
                "last_name": last_name,
            }
            user = ensure_seed_user(
                tenant_slug=tenant.slug,
                profile=profile,
                password=password,
            )
            _ensure_membership(
                actor=owner,
                tenant=tenant,
                user=user,
                role=role,
            )
            tenant_users.append(user)
        users_by_tenant[tenant.slug] = tenant_users
    return users_by_tenant
