from apps.reporting.access.report_registry import ReportDefinition, ReportRegistry

__all__ = ["TENANTS_REPORT_REGISTRY", "register_tenants_report_definitions"]


TENANTS_REPORT_REGISTRY = {
    # Tenant
    "tenants.tenant.detail": ReportDefinition(key="tenants.tenant.detail", permission="tenants.view", provider="apps.reporting.services.data.tenants:get_tenant", warehouse_scope=False, label="Tenant detail", category="tenants"),
    "tenants.tenant.by_status": ReportDefinition(key="tenants.tenant.by_status", permission="tenants.view", provider="apps.reporting.services.data.tenants:get_tenants_by_status", warehouse_scope=False, label="Tenants by status", category="tenants"),
    "tenants.tenant.by_country": ReportDefinition(key="tenants.tenant.by_country", permission="tenants.view", provider="apps.reporting.services.data.tenants:get_tenants_by_country", warehouse_scope=False, label="Tenants by country", category="tenants"),
    "tenants.tenant.by_currency": ReportDefinition(key="tenants.tenant.by_currency", permission="tenants.view", provider="apps.reporting.services.data.tenants:get_tenants_by_currency", warehouse_scope=False, label="Tenants by currency", category="tenants"),
    "tenants.tenant.summary": ReportDefinition(key="tenants.tenant.summary", permission="tenants.view", provider="apps.reporting.services.data.tenants:get_tenants_summary", warehouse_scope=False, label="Tenant summary", category="tenants"),
    "tenants.tenant.lifecycle": ReportDefinition(key="tenants.tenant.lifecycle", permission="tenants.view", provider="apps.reporting.services.data.tenants:get_tenant_lifecycle_summary", warehouse_scope=False, label="Tenant lifecycle", category="tenants"),

    # Memberships
    "tenants.memberships.list": ReportDefinition(key="tenants.memberships.list", permission="tenants.memberships.view", provider="apps.reporting.services.data.tenants:get_memberships", warehouse_scope=False, label="Memberships", category="tenants"),
    "tenants.memberships.by_role": ReportDefinition(key="tenants.memberships.by_role", permission="tenants.memberships.view", provider="apps.reporting.services.data.tenants:get_memberships_by_role", warehouse_scope=False, label="Memberships by role", category="tenants"),
    "tenants.memberships.by_status": ReportDefinition(key="tenants.memberships.by_status", permission="tenants.memberships.view", provider="apps.reporting.services.data.tenants:get_memberships_by_status", warehouse_scope=False, label="Memberships by status", category="tenants"),
    "tenants.memberships.active": ReportDefinition(key="tenants.memberships.active", permission="tenants.memberships.view", provider="apps.reporting.services.data.tenants:get_active_memberships", warehouse_scope=False, label="Active memberships", category="tenants"),
    "tenants.memberships.suspended": ReportDefinition(key="tenants.memberships.suspended", permission="tenants.memberships.view", provider="apps.reporting.services.data.tenants:get_suspended_memberships", warehouse_scope=False, label="Suspended memberships", category="tenants"),
    "tenants.memberships.owners": ReportDefinition(key="tenants.memberships.owners", permission="tenants.memberships.view", provider="apps.reporting.services.data.tenants:get_owner_memberships", warehouse_scope=False, label="Owner memberships", category="tenants"),
    "tenants.memberships.recent": ReportDefinition(key="tenants.memberships.recent", permission="tenants.memberships.view", provider="apps.reporting.services.data.tenants:get_recent_memberships", warehouse_scope=False, label="Recent memberships", category="tenants"),
    "tenants.memberships.summary": ReportDefinition(key="tenants.memberships.summary", permission="tenants.memberships.view", provider="apps.reporting.services.data.tenants:get_memberships_summary", warehouse_scope=False, label="Memberships summary", category="tenants"),

    # Invitations
    "tenants.invitations.list": ReportDefinition(key="tenants.invitations.list", permission="tenants.invitations.view", provider="apps.reporting.services.data.tenants:get_invitations", warehouse_scope=False, label="Invitations", category="tenants"),
    "tenants.invitations.by_status": ReportDefinition(key="tenants.invitations.by_status", permission="tenants.invitations.view", provider="apps.reporting.services.data.tenants:get_invitations_by_status", warehouse_scope=False, label="Invitations by status", category="tenants"),
    "tenants.invitations.pending": ReportDefinition(key="tenants.invitations.pending", permission="tenants.invitations.view", provider="apps.reporting.services.data.tenants:get_pending_invitations", warehouse_scope=False, label="Pending invitations", category="tenants"),
    "tenants.invitations.expired": ReportDefinition(key="tenants.invitations.expired", permission="tenants.invitations.view", provider="apps.reporting.services.data.tenants:get_expired_invitations", warehouse_scope=False, label="Expired invitations", category="tenants"),
    "tenants.invitations.expiring_soon": ReportDefinition(key="tenants.invitations.expiring_soon", permission="tenants.invitations.view", provider="apps.reporting.services.data.tenants:get_expiring_invitations", warehouse_scope=False, label="Expiring invitations", category="tenants"),
    "tenants.invitations.acceptance_rate": ReportDefinition(key="tenants.invitations.acceptance_rate", permission="tenants.invitations.view", provider="apps.reporting.services.data.tenants:get_invitation_acceptance_rate", warehouse_scope=False, label="Invitation acceptance rate", category="tenants"),
    "tenants.invitations.summary": ReportDefinition(key="tenants.invitations.summary", permission="tenants.invitations.view", provider="apps.reporting.services.data.tenants:get_invitations_summary", warehouse_scope=False, label="Invitations summary", category="tenants"),

    # Domains
    "tenants.domains.list": ReportDefinition(key="tenants.domains.list", permission="tenants.domains.view", provider="apps.reporting.services.data.tenants:get_domains", warehouse_scope=False, label="Domains", category="tenants"),
    "tenants.domains.by_status": ReportDefinition(key="tenants.domains.by_status", permission="tenants.domains.view", provider="apps.reporting.services.data.tenants:get_domains_by_status", warehouse_scope=False, label="Domains by status", category="tenants"),
    "tenants.domains.verified": ReportDefinition(key="tenants.domains.verified", permission="tenants.domains.view", provider="apps.reporting.services.data.tenants:get_verified_domains", warehouse_scope=False, label="Verified domains", category="tenants"),
    "tenants.domains.primary": ReportDefinition(key="tenants.domains.primary", permission="tenants.domains.view", provider="apps.reporting.services.data.tenants:get_primary_domain", warehouse_scope=False, label="Primary domain", category="tenants"),
    "tenants.domains.verification_rate": ReportDefinition(key="tenants.domains.verification_rate", permission="tenants.domains.view", provider="apps.reporting.services.data.tenants:get_domain_verification_rate", warehouse_scope=False, label="Domain verification rate", category="tenants"),
    "tenants.domains.summary": ReportDefinition(key="tenants.domains.summary", permission="tenants.domains.view", provider="apps.reporting.services.data.tenants:get_domains_summary", warehouse_scope=False, label="Domains summary", category="tenants"),

    # Settings
    "tenants.settings.detail": ReportDefinition(key="tenants.settings.detail", permission="tenants.settings.view", provider="apps.reporting.services.data.tenants:get_tenant_settings", warehouse_scope=False, label="Tenant settings", category="tenants"),
    "tenants.settings.currency_breakdown": ReportDefinition(key="tenants.settings.currency_breakdown", permission="tenants.settings.view", provider="apps.reporting.services.data.tenants:get_settings_currency_breakdown", warehouse_scope=False, label="Settings by currency", category="tenants"),
    "tenants.settings.timezone_breakdown": ReportDefinition(key="tenants.settings.timezone_breakdown", permission="tenants.settings.view", provider="apps.reporting.services.data.tenants:get_settings_timezone_breakdown", warehouse_scope=False, label="Settings by timezone", category="tenants"),
    "tenants.settings.inventory_policy": ReportDefinition(key="tenants.settings.inventory_policy", permission="tenants.settings.view", provider="apps.reporting.services.data.tenants:get_settings_inventory_policy_breakdown", warehouse_scope=False, label="Inventory policy breakdown", category="tenants"),
    "tenants.settings.summary": ReportDefinition(key="tenants.settings.summary", permission="tenants.settings.view", provider="apps.reporting.services.data.tenants:get_settings_summary", warehouse_scope=False, label="Settings summary", category="tenants"),

    # Quotas
    "tenants.quotas.list": ReportDefinition(key="tenants.quotas.list", permission="tenants.quotas.view", provider="apps.reporting.services.data.tenants:get_quotas", warehouse_scope=False, label="Quotas", category="tenants"),
    "tenants.quotas.utilization": ReportDefinition(key="tenants.quotas.utilization", permission="tenants.quotas.view", provider="apps.reporting.services.data.tenants:get_quota_utilization", warehouse_scope=False, label="Quota utilization", category="tenants"),
    "tenants.quotas.at_capacity": ReportDefinition(key="tenants.quotas.at_capacity", permission="tenants.quotas.view", provider="apps.reporting.services.data.tenants:get_quotas_at_capacity", warehouse_scope=False, label="Quotas at capacity", category="tenants"),
    "tenants.quotas.summary": ReportDefinition(key="tenants.quotas.summary", permission="tenants.quotas.view", provider="apps.reporting.services.data.tenants:get_quotas_summary", warehouse_scope=False, label="Quotas summary", category="tenants"),

    # Audit
    "tenants.audit.events": ReportDefinition(key="tenants.audit.events", permission="tenants.audit.view", provider="apps.reporting.services.data.tenants:get_tenant_audit_events", warehouse_scope=False, label="Tenant audit events", category="tenants"),
    "tenants.audit.summary": ReportDefinition(key="tenants.audit.summary", permission="tenants.audit.view", provider="apps.reporting.services.data.tenants:get_tenant_audit_summary", warehouse_scope=False, label="Tenant audit summary", category="tenants"),
    "tenants.audit.activity_feed": ReportDefinition(key="tenants.audit.activity_feed", permission="tenants.audit.view", provider="apps.reporting.services.data.tenants:get_tenant_activity_feed", warehouse_scope=False, label="Tenant activity feed", category="tenants"),
}


def register_tenants_report_definitions():
    for definition in TENANTS_REPORT_REGISTRY.values():
        ReportRegistry.register(definition)