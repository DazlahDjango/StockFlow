from django.urls import path, re_path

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


_SLUG = r"[a-z0-9][a-z0-9-]{0,62}"
_TENANT = rf"^t/{_SLUG}/"


urlpatterns = [
    path("tenants/", TenantListCreateView.as_view(), name="tenant-list-create"),

    path("invitations/accept/", InvitationAcceptView.as_view(), name="invitation-accept"),
    path("invitations/decline/", InvitationDeclineView.as_view(), name="invitation-decline"),

    re_path(rf"{_TENANT}$", TenantDetailView.as_view(), name="tenant-detail"),
    re_path(rf"{_TENANT}activate/$", TenantActivateView.as_view(), name="tenant-activate"),
    re_path(rf"{_TENANT}suspend/$", TenantSuspendView.as_view(), name="tenant-suspend"),
    re_path(rf"{_TENANT}archive/$", TenantArchiveView.as_view(), name="tenant-archive"),
    re_path(rf"{_TENANT}transfer-ownership/$", TenantTransferOwnershipView.as_view(), name="tenant-transfer-ownership"),
    re_path(rf"{_TENANT}context/$", ContextView.as_view(), name="context"),

    re_path(rf"{_TENANT}members/$", MembershipListView.as_view(), name="membership-list"),
    re_path(rf"{_TENANT}members/(?P<membership_id>\d+)/$", MembershipDetailView.as_view(), name="membership-detail"),
    re_path(rf"{_TENANT}members/(?P<membership_id>\d+)/role/$", MembershipChangeRoleView.as_view(), name="membership-change-role"),
    re_path(rf"{_TENANT}members/(?P<membership_id>\d+)/suspend/$", MembershipSuspendView.as_view(), name="membership-suspend"),
    re_path(rf"{_TENANT}members/(?P<membership_id>\d+)/reactivate/$", MembershipReactivateView.as_view(), name="membership-reactivate"),

    re_path(rf"{_TENANT}invitations/$", InvitationListView.as_view(), name="invitation-list"),
    re_path(rf"{_TENANT}invitations/revoke/$", InvitationRevokeView.as_view(), name="invitation-revoke"),

    re_path(rf"{_TENANT}domains/$", DomainListCreateView.as_view(), name="domain-list-create"),
    re_path(rf"{_TENANT}domains/(?P<domain_id>\d+)/verify/$", DomainVerifyView.as_view(), name="domain-verify"),
    re_path(rf"{_TENANT}domains/(?P<domain_id>\d+)/$", DomainDetailView.as_view(), name="domain-detail"),

    re_path(rf"{_TENANT}settings/$", SettingsView.as_view(), name="settings"),
    re_path(rf"{_TENANT}settings/reset/$", SettingsResetView.as_view(), name="settings-reset"),
]