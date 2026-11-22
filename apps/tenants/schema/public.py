PUBLIC_SCHEMA_NAME = "public"

PUBLIC_MODEL_LABELS = frozenset({
    "tenants.tenant",
    "tenants.tenantmembership",
    "tenants.tenantinvitation",
    "tenants.tenantdomain",
    "tenants.tenantsettings",
    "tenants.tenantquota",
    "accounts.user",
    "common.auditevent",
    "auth.group",
    "auth.permission",
    "contenttypes.contenttype",
})


def is_public_model(model):
    return model._meta.label_lower in PUBLIC_MODEL_LABELS