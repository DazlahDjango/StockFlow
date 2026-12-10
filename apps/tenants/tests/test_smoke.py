def test_tenant_fixture(tenant, owner_user):
    assert tenant.slug == "test-tenant"
    assert tenant.owner_id == owner_user.pk
    assert tenant.settings is not None


def test_two_tenants_isolated(tenant, other_tenant):
    assert tenant.pk != other_tenant.pk
    assert tenant.owner_id != other_tenant.owner_id