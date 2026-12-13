import os


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

    import django

    django.setup()

    from scripts.seed import seed_all

    password = os.environ.get("STOCKFLOW_SEED_PASSWORD")
    if not password:
        raise SystemExit("Set STOCKFLOW_SEED_PASSWORD to a strong password before running the seed.")

    result = seed_all(password=password)
    from apps.tenants.models import TenantMembership

    for tenant in result["tenants"]:
        owner = result["owners"][tenant.slug]
        members = result["members"][tenant.slug]
        warehouses = result["warehouses"][tenant.slug]
        print(
            f"{tenant.slug}: tenant_id={tenant.pk}, owner={owner.email}, "
            f"members={len(members) + 1}, warehouses={len(warehouses)}"
        )
        for warehouse in warehouses:
            print(f"  warehouse_id={warehouse.pk}, slug={warehouse.slug}")
        for user in [owner, *members]:
            membership = TenantMembership.objects.for_tenant(tenant).filter(user=user).first()
            print(f"  {membership.role}: {user.email}")


if __name__ == "__main__":
    main()
