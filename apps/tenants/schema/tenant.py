TENANT_SCHEMA_PREFIX = "tenant_"


def tenant_schema_name(tenant):
    if tenant is None:
        return None
    return f"{TENANT_SCHEMA_PREFIX}{tenant.slug.replace('-', '_')}"