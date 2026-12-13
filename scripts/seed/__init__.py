def seed_all(*, password):
    from django.db import transaction

    from scripts.seed.accounts import seed_tenant_accounts
    from scripts.seed.tenants import seed_tenants
    from scripts.seed.warehouse import seed_warehouses

    with transaction.atomic():
        tenants, owners = seed_tenants(password=password)
        members = seed_tenant_accounts(tenants=tenants, owners=owners, password=password)
        warehouses = seed_warehouses(tenants=tenants, owners=owners)
        return {
            "tenants": tenants,
            "owners": owners,
            "members": members,
            "warehouses": warehouses,
        }
