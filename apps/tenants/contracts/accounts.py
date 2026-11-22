from .registry import register_contract


def _assert_accounts_contract():
    from apps.accounts.models import User
    from apps.tenants.models import TenantMembership

    membership_user_field = TenantMembership._meta.get_field("user")
    assert membership_user_field.remote_field.get_accessor_name() == "memberships", "TenantMembership.user must use related_name='memberships' for accounts.UserQuerySet.for_tenant"
    assert membership_user_field.remote_field.model._meta.label_lower == User._meta.label_lower, "TenantMembership.user must point at accounts.User"


register_contract(
    "accounts",
    description="Contracts assumed by apps.accounts about apps.tenants.",
    assertions=_assert_accounts_contract,
)