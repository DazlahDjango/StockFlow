def handle_tenant_created(tenant):
    return None


def handle_tenant_status_change(tenant):
    if tenant.status == "suspended":
        return None
    if tenant.status == "active":
        return None
    if tenant.status == "archived":
        return None
    return None