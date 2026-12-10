# apps/catalog/tests/factories.py

import factory
from factory.django import DjangoModelFactory

from apps.accounts.models import User
from apps.catalog.constants import (
    AttributeScope,
    AttributeValueType,
    CatalogStatus,
    ProductImageRole,
    ProductLifecycleStage,
    ProductType,
    UnitOfMeasureType,
    VariantStatus,
)
from apps.catalog.models import (
    Category,
    Product,
    ProductAttribute,
    ProductAttributeValue,
    ProductImage,
    ProductVariant,
    UnitOfMeasure,
)
from apps.tenants.models import Tenant, TenantMembership


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
        django_get_or_create = ("email",)

    email = factory.Sequence(lambda n: f"catalog-user{n}@test.local")
    username = factory.Sequence(lambda n: f"catalog_user_{n}")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    is_active = True
    is_email_verified = True

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        password = kwargs.pop("password", None)
        user = model_class(*args, **kwargs)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user


class TenantFactory(DjangoModelFactory):
    class Meta:
        model = Tenant

    slug = factory.Sequence(lambda n: f"catalog-tenant-{n}")
    name = factory.Faker("company")
    owner = factory.SubFactory(UserFactory)
    status = "active"
    country = "KE"
    currency = "KES"
    timezone = "Africa/Nairobi"


class TenantMembershipFactory(DjangoModelFactory):
    class Meta:
        model = TenantMembership

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    role = "tenant_admin"
    status = "active"
    is_active = True


class CategoryFactory(DjangoModelFactory):
    class Meta:
        model = Category

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Category {n}")
    slug = factory.Sequence(lambda n: f"category-{n}")
    description = factory.Faker("sentence")
    status = CatalogStatus.ACTIVE
    display_order = 0
    is_featured = False


class UnitOfMeasureFactory(DjangoModelFactory):
    class Meta:
        model = UnitOfMeasure

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Unit {n}")
    code = factory.Sequence(lambda n: f"U{n:04d}")
    symbol = "u"
    uom_type = UnitOfMeasureType.COUNT
    status = CatalogStatus.ACTIVE
    is_base_unit = False
    is_default = False
    conversion_factor = 1
    precision = 2
    display_order = 0


class ProductAttributeFactory(DjangoModelFactory):
    class Meta:
        model = ProductAttribute

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Attribute {n}")
    code = factory.Sequence(lambda n: f"attr-{n}")
    description = ""
    scope = AttributeScope.PRODUCT
    value_type = AttributeValueType.TEXT
    status = CatalogStatus.ACTIVE
    is_required = False
    is_filterable = False
    is_variant_defining = False
    display_order = 0
    default_value = ""


class ProductFactory(DjangoModelFactory):
    class Meta:
        model = Product

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Product {n}")
    slug = factory.Sequence(lambda n: f"product-{n}")
    sku = factory.Sequence(lambda n: f"SKU-{n:06d}")
    barcode = ""
    short_description = ""
    description = ""
    category = None
    unit_of_measure = None
    product_type = ProductType.GOODS
    status = CatalogStatus.ACTIVE
    lifecycle_stage = ProductLifecycleStage.ACTIVE
    is_stock_tracked = True
    is_purchasable = True
    is_sellable = True
    is_featured = False
    low_stock_threshold = 0
    reorder_point = 0
    reorder_quantity = 0
    cost_price = 0
    sell_price = 0
    currency = "KES"
    weight = 0
    length = 0
    width = 0
    height = 0


class ProductVariantFactory(DjangoModelFactory):
    class Meta:
        model = ProductVariant

    tenant = factory.LazyAttribute(lambda o: o.product.tenant)
    product = factory.SubFactory(ProductFactory)
    name = factory.Sequence(lambda n: f"Variant {n}")
    sku = factory.Sequence(lambda n: f"VSKU-{n:06d}")
    barcode = ""
    status = VariantStatus.ACTIVE
    is_default = False
    is_stock_tracked = True
    cost_price = 0
    sell_price = 0
    weight = 0
    length = 0
    width = 0
    height = 0
    display_order = 0


class ProductAttributeValueFactory(DjangoModelFactory):
    class Meta:
        model = ProductAttributeValue

    tenant = factory.LazyAttribute(lambda o: o.attribute.tenant)
    attribute = factory.SubFactory(ProductAttributeFactory)
    product = factory.SubFactory(ProductFactory)
    variant = None
    value_text = factory.Faker("word")
    display_order = 0


class ProductImageFactory(DjangoModelFactory):
    class Meta:
        model = ProductImage

    tenant = factory.LazyAttribute(lambda o: o.product.tenant)
    product = factory.SubFactory(ProductFactory)
    variant = None
    url = factory.Sequence(lambda n: f"https://cdn.test.local/images/{n}.png")
    alt_text = ""
    role = ProductImageRole.GALLERY
    display_order = 0
    is_primary = False
    width = 0
    height = 0
    file_size = 0
    checksum = ""