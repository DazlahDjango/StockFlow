from functools import wraps

from django.urls import path, register_converter

from apps.tenants.api.views import (
    ContextView,
    DomainDetailView,
    DomainListCreateView,
    DomainVerifyView,
    InvitationAcceptView,
    InvitationDeclineView,
    InvitationListView,
    InvitationRevokeView,
    MembershipChangeRoleView,
    MembershipDetailView,
    MembershipListView,
    MembershipReactivateView,
    MembershipSuspendView,
    SettingsResetView,
    SettingsView,
    TenantActivateView,
    TenantArchiveView,
    TenantDetailView,
    TenantListCreateView,
    TenantSuspendView,
    TenantTransferOwnershipView,
)


app_name = "tenants"


class TenantSlugConverter:
    regex = r"[a-z0-9][a-z0-9-]{0,62}"

    def to_python(self, value):
        return value

    def to_url(self, value):
        return str(value)


register_converter(TenantSlugConverter, "tenant_slug")

_TENANT = "t/<tenant_slug:tenant_slug>/"


def _tenant_view(view_class):
    callback = view_class.as_view()

    @wraps(callback)
    def wrapped(request, *args, tenant_slug=None, **kwargs):
        return callback(request, *args, **kwargs)

    return wrapped


urlpatterns = [
    path("tenants/", TenantListCreateView.as_view(), name="tenant-list-create"),

    path("invitations/accept/", InvitationAcceptView.as_view(), name="invitation-accept"),
    path("invitations/decline/", InvitationDeclineView.as_view(), name="invitation-decline"),

    path(_TENANT, _tenant_view(TenantDetailView), name="tenant-detail"),
    path(f"{_TENANT}activate/", _tenant_view(TenantActivateView), name="tenant-activate"),
    path(f"{_TENANT}suspend/", _tenant_view(TenantSuspendView), name="tenant-suspend"),
    path(f"{_TENANT}archive/", _tenant_view(TenantArchiveView), name="tenant-archive"),
    path(f"{_TENANT}transfer-ownership/", _tenant_view(TenantTransferOwnershipView), name="tenant-transfer-ownership"),
    path(f"{_TENANT}context/", _tenant_view(ContextView), name="context"),

    path(f"{_TENANT}members/", _tenant_view(MembershipListView), name="membership-list"),
    path(f"{_TENANT}members/<int:membership_id>/", _tenant_view(MembershipDetailView), name="membership-detail"),
    path(f"{_TENANT}members/<int:membership_id>/role/", _tenant_view(MembershipChangeRoleView), name="membership-change-role"),
    path(f"{_TENANT}members/<int:membership_id>/suspend/", _tenant_view(MembershipSuspendView), name="membership-suspend"),
    path(f"{_TENANT}members/<int:membership_id>/reactivate/", _tenant_view(MembershipReactivateView), name="membership-reactivate"),

    path(f"{_TENANT}invitations/", _tenant_view(InvitationListView), name="invitation-list"),
    path(f"{_TENANT}invitations/revoke/", _tenant_view(InvitationRevokeView), name="invitation-revoke"),

    path(f"{_TENANT}domains/", _tenant_view(DomainListCreateView), name="domain-list-create"),
    path(f"{_TENANT}domains/<int:domain_id>/verify/", _tenant_view(DomainVerifyView), name="domain-verify"),
    path(f"{_TENANT}domains/<int:domain_id>/", _tenant_view(DomainDetailView), name="domain-detail"),

    path(f"{_TENANT}settings/", _tenant_view(SettingsView), name="settings"),
    path(f"{_TENANT}settings/reset/", _tenant_view(SettingsResetView), name="settings-reset"),
]