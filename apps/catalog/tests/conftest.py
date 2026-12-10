# apps/catalog/tests/conftest.py

import pytest

from apps.catalog.constants import AttributeScope, CatalogStatus, ProductLifecycleStage, UnitOfMeasureType


@pytest.fixture
def owner_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="catalog-owner@test.local", username="catalog_owner", password="test-pass-123")


@pytest.fixture
def other_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="catalog-other@test.local", username="catalog_other", password="test-pass-123")


@pytest.fixture
def tenant(owner_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=owner_user, slug="catalog-test", name="Catalog Test Tenant")


@pytest.fixture
def other_tenant(other_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=other_user, slug="catalog-other", name="Catalog Other Tenant")


@pytest.fixture
def two_tenants(tenant, other_tenant):
    return tenant, other_tenant


@pytest.fixture
def actor(tenant, owner_user):
    from apps.accounts.access.actor import Actor
    from apps.catalog.access.policies import CATALOG_POLICIES
    from apps.tenants.models import TenantMembership

    membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    permission_codes = frozenset(
        perm for policy in CATALOG_POLICIES for perm in policy.required_permissions
    )
    return Actor(
        user_id=str(owner_user.pk),
        tenant_id=str(tenant.pk),
        membership_id=str(membership.pk) if membership else "",
        email=owner_user.email,
        user_type=owner_user.user_type,
        role_codes=frozenset([membership.role]) if membership else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=True,
        is_tenant_admin=True,
        is_superuser=owner_user.is_superuser,
    )


@pytest.fixture
def other_actor(other_tenant, other_user):
    from apps.accounts.access.actor import Actor
    from apps.catalog.access.policies import CATALOG_POLICIES
    from apps.tenants.models import TenantMembership

    membership = TenantMembership.objects.resolve_for(other_user, other_tenant)
    permission_codes = frozenset(
        perm for policy in CATALOG_POLICIES for perm in policy.required_permissions
    )
    return Actor(
        user_id=str(other_user.pk),
        tenant_id=str(other_tenant.pk),
        membership_id=str(membership.pk) if membership else "",
        email=other_user.email,
        user_type=other_user.user_type,
        role_codes=frozenset([membership.role]) if membership else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=True,
        is_tenant_admin=True,
        is_superuser=other_user.is_superuser,
    )


@pytest.fixture
def category(tenant):
    from apps.catalog.models import Category
    return Category.objects.create(tenant=tenant, name="Test Category", slug="test-category", status=CatalogStatus.ACTIVE)


@pytest.fixture
def other_category(other_tenant):
    from apps.catalog.models import Category
    return Category.objects.create(tenant=other_tenant, name="Other Category", slug="other-category", status=CatalogStatus.ACTIVE)


@pytest.fixture
def unit_of_measure(tenant):
    from apps.catalog.models import UnitOfMeasure
    return UnitOfMeasure.objects.create(
        tenant=tenant,
        name="Piece",
        code="PCS",
        symbol="pc",
        uom_type=UnitOfMeasureType.COUNT,
        status=CatalogStatus.ACTIVE,
    )


@pytest.fixture
def product(tenant, category, unit_of_measure):
    from apps.catalog.models import Product
    return Product.objects.create(
        tenant=tenant,
        name="Test Product",
        slug="test-product",
        sku="SKU-000001",
        category=category,
        unit_of_measure=unit_of_measure,
        status=CatalogStatus.ACTIVE,
        lifecycle_stage=ProductLifecycleStage.ACTIVE,
    )


@pytest.fixture
def other_product(other_tenant):
    from apps.catalog.models import Product
    return Product.objects.create(
        tenant=other_tenant,
        name="Other Product",
        slug="other-product",
        sku="SKU-OTHER-001",
        status=CatalogStatus.ACTIVE,
    )


@pytest.fixture
def variant(product):
    from apps.catalog.models import ProductVariant
    return ProductVariant.objects.create(tenant=product.tenant, product=product, name="Variant A", sku="VSKU-000001")


@pytest.fixture
def attribute(tenant):
    from apps.catalog.models import ProductAttribute
    return ProductAttribute.objects.create(
        tenant=tenant,
        name="Color",
        code="color",
        scope=AttributeScope.PRODUCT,
        value_type="text",
        status=CatalogStatus.ACTIVE,
    )


@pytest.fixture
def attribute_value(attribute, product):
    from apps.catalog.models import ProductAttributeValue
    return ProductAttributeValue.objects.create(tenant=attribute.tenant, attribute=attribute, product=product, value_text="red")


@pytest.fixture
def image(product):
    from apps.catalog.models import ProductImage
    return ProductImage.objects.create(tenant=product.tenant, product=product, url="https://cdn.test.local/images/1.png", role="gallery")