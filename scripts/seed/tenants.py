from django.db import transaction

from apps.tenants.models import Tenant
from apps.tenants.services import create_tenant
from scripts.seed.accounts import seed_owner_user


TENANT_FIXTURES = (
    {
        "slug": "kifaru-outdoor",
        "name": "Kifaru Outdoor Supply",
        "legal_name": "Kifaru Outdoor Supply Limited",
        "contact_email": "contact@kifaru-outdoor.example.test",
        "contact_phone": "+254700100101",
        "country": "KE",
        "currency": "KES",
        "timezone": "Africa/Nairobi",
        "owner": {"first_name": "Amina", "last_name": "Njoroge"},
    },
    {
        "slug": "maji-fresh",
        "name": "Maji Fresh Foods",
        "legal_name": "Maji Fresh Foods Limited",
        "contact_email": "contact@maji-fresh.example.test",
        "contact_phone": "+254700100202",
        "country": "KE",
        "currency": "KES",
        "timezone": "Africa/Nairobi",
        "owner": {"first_name": "Peter", "last_name": "Kamau"},
    },
    {
        "slug": "jua-hardware",
        "name": "Jua Hardware Distribution",
        "legal_name": "Jua Hardware Distribution Limited",
        "contact_email": "contact@jua-hardware.example.test",
        "contact_phone": "+254700100303",
        "country": "KE",
        "currency": "KES",
        "timezone": "Africa/Nairobi",
        "owner": {"first_name": "Grace", "last_name": "Wekesa"},
    },
)


@transaction.atomic
def seed_tenants(*, password):
    tenants = []
    owners = {}

    for fixture in TENANT_FIXTURES:
        slug = fixture["slug"]
        owner = seed_owner_user(
            tenant_slug=slug,
            profile=fixture["owner"],
            password=password,
        )
        tenant = Tenant.all_objects.filter(slug=slug).first()
        if tenant is None:
            tenant = create_tenant(
                actor=owner,
                owner=owner,
                **{key: value for key, value in fixture.items() if key not in {"slug", "owner"}},
                slug=slug,
            )
        elif tenant.owner_id != owner.pk:
            raise RuntimeError(
                f"Seed tenant '{slug}' is already owned by a different account; "
                "refusing to change ownership."
            )

        tenants.append(tenant)
        owners[slug] = owner

    return tenants, owners
