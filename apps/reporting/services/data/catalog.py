# apps/reporting/services/data/catalog.py
from django.db.models import Count, Q

from apps.reporting.services.data._common import date_bounds, tenant_or_none

__all__ = [
    "get_categories",
    "get_categories_by_status",
    "get_root_categories",
    "get_leaf_categories",
    "get_category_depth_distribution",
    "get_empty_categories",
    "get_recent_categories",
    "get_categories_summary",
    "get_uoms",
    "get_uoms_by_type",
    "get_base_uoms",
    "get_default_uoms",
    "get_unused_uoms",
    "get_uoms_summary",
    "get_products",
    "get_products_by_status",
    "get_products_by_type",
    "get_products_by_lifecycle_stage",
    "get_stock_tracked_products",
    "get_purchasable_products",
    "get_sellable_products",
    "get_products_missing_sku",
    "get_products_missing_category",
    "get_products_without_images",
    "get_products_without_variants",
    "get_products_by_category",
    "get_recent_products",
    "get_products_summary",
    "get_attributes",
    "get_attributes_by_scope",
    "get_attributes_by_value_type",
    "get_required_attributes",
    "get_filterable_attributes",
    "get_unused_attributes",
    "get_attributes_summary",
    "get_variants",
    "get_variants_by_status",
    "get_variants_by_product",
    "get_default_variants",
    "get_stock_tracked_variants",
    "get_variants_without_sku",
    "get_recent_variants",
    "get_variants_summary",
    "get_images",
    "get_images_by_role",
    "get_primary_images",
    "get_gallery_images",
    "get_images_summary",
]


def _category_qs(scope):
    from apps.catalog.models import Category
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Category.objects.none()
    return Category.objects.for_tenant(tenant).alive()


def _uom_qs(scope):
    from apps.catalog.models import UnitOfMeasure
    tenant = tenant_or_none(scope)
    if tenant is None:
        return UnitOfMeasure.objects.none()
    return UnitOfMeasure.objects.for_tenant(tenant).alive()


def _product_qs(scope):
    from apps.catalog.models import Product
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Product.objects.none()
    return Product.objects.for_tenant(tenant).alive()


def _attribute_qs(scope):
    from apps.catalog.models import ProductAttribute
    tenant = tenant_or_none(scope)
    if tenant is None:
        return ProductAttribute.objects.none()
    return ProductAttribute.objects.for_tenant(tenant).alive()


def _variant_qs(scope):
    from apps.catalog.models import ProductVariant
    tenant = tenant_or_none(scope)
    if tenant is None:
        return ProductVariant.objects.none()
    return ProductVariant.objects.for_tenant(tenant).alive()


def _image_qs(scope):
    from apps.catalog.models import ProductImage
    tenant = tenant_or_none(scope)
    if tenant is None:
        return ProductImage.objects.none()
    return ProductImage.objects.for_tenant(tenant).alive()


def get_categories(scope, *, status=None, parent_id=None):
    qs = _category_qs(scope)
    if status: qs = qs.filter(status=status)
    if parent_id: qs = qs.filter(parent_id=parent_id)
    return qs.order_by("path", "name", "id")


def get_categories_by_status(scope):
    return list(_category_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_root_categories(scope):
    return _category_qs(scope).filter(parent__isnull=True).order_by("name", "id")


def get_leaf_categories(scope):
    return _category_qs(scope).filter(children__isnull=True).order_by("name", "id")


def get_category_depth_distribution(scope):
    return list(_category_qs(scope).values("depth").annotate(count=Count("id")).order_by("depth"))


def get_empty_categories(scope):
    return _category_qs(scope).filter(products__isnull=True).order_by("name", "id")


def get_recent_categories(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _category_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at", "id")


def get_categories_summary(scope):
    start, end = date_bounds(scope, days=30)
    qs = _category_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        inactive=Count("id", filter=Q(status="inactive")),
        draft=Count("id", filter=Q(status="draft")),
        archived=Count("id", filter=Q(status="archived")),
        roots=Count("id", filter=Q(parent__isnull=True)),
        leaves=Count("id", filter=Q(children__isnull=True)),
        recent=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_uoms(scope, *, uom_type=None, status=None, is_base_unit=None):
    qs = _uom_qs(scope)
    if uom_type: qs = qs.filter(uom_type=uom_type)
    if status: qs = qs.filter(status=status)
    if is_base_unit is not None: qs = qs.filter(is_base_unit=is_base_unit)
    return qs.order_by("uom_type", "name", "id")


def get_uoms_by_type(scope):
    return list(_uom_qs(scope).values("uom_type").annotate(count=Count("id")).order_by("uom_type"))


def get_base_uoms(scope):
    return _uom_qs(scope).filter(is_base_unit=True).order_by("uom_type", "name", "id")


def get_default_uoms(scope):
    return _uom_qs(scope).filter(is_default=True).order_by("uom_type", "name", "id")


def get_unused_uoms(scope):
    return _uom_qs(scope).filter(products__isnull=True).order_by("uom_type", "name", "id")


def get_uoms_summary(scope):
    qs = _uom_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        inactive=Count("id", filter=Q(status="inactive")),
        base_units=Count("id", filter=Q(is_base_unit=True)),
        default_units=Count("id", filter=Q(is_default=True)),
        unused=Count("id", filter=Q(products__isnull=True)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_products(scope, *, status=None, product_type=None, lifecycle_stage=None, category_id=None, is_stock_tracked=None, is_purchasable=None, is_sellable=None):
    qs = _product_qs(scope)
    if status: qs = qs.filter(status=status)
    if product_type: qs = qs.filter(product_type=product_type)
    if lifecycle_stage: qs = qs.filter(lifecycle_stage=lifecycle_stage)
    if category_id: qs = qs.filter(category_id=category_id)
    if is_stock_tracked is not None: qs = qs.filter(is_stock_tracked=is_stock_tracked)
    if is_purchasable is not None: qs = qs.filter(is_purchasable=is_purchasable)
    if is_sellable is not None: qs = qs.filter(is_sellable=is_sellable)
    return qs.order_by("name", "id")


def get_products_by_status(scope):
    return list(_product_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_products_by_type(scope):
    return list(_product_qs(scope).values("product_type").annotate(count=Count("id")).order_by("product_type"))


def get_products_by_lifecycle_stage(scope):
    return list(_product_qs(scope).values("lifecycle_stage").annotate(count=Count("id")).order_by("lifecycle_stage"))


def get_stock_tracked_products(scope):
    return _product_qs(scope).filter(is_stock_tracked=True).order_by("name", "id")


def get_purchasable_products(scope):
    return _product_qs(scope).filter(is_purchasable=True).order_by("name", "id")


def get_sellable_products(scope):
    return _product_qs(scope).filter(is_sellable=True).order_by("name", "id")


def get_products_missing_sku(scope):
    return _product_qs(scope).filter(Q(sku__isnull=True) | Q(sku="")).order_by("name", "id")


def get_products_missing_category(scope):
    return _product_qs(scope).filter(category__isnull=True).order_by("name", "id")


def get_products_without_images(scope):
    return _product_qs(scope).filter(images__isnull=True).order_by("name", "id")


def get_products_without_variants(scope):
    return _product_qs(scope).filter(variants__isnull=True).order_by("name", "id")


def get_products_by_category(scope):
    return list(_product_qs(scope).values("category_id", "category__name").annotate(count=Count("id")).order_by("-count"))


def get_recent_products(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _product_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at", "id")


def get_products_summary(scope):
    start, end = date_bounds(scope, days=30)
    qs = _product_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        inactive=Count("id", filter=Q(status="inactive")),
        draft=Count("id", filter=Q(status="draft")),
        archived=Count("id", filter=Q(status="archived")),
        stock_tracked=Count("id", filter=Q(is_stock_tracked=True)),
        purchasable=Count("id", filter=Q(is_purchasable=True)),
        sellable=Count("id", filter=Q(is_sellable=True)),
        missing_category=Count("id", filter=Q(category__isnull=True)),
        without_variants=Count("id", filter=Q(variants__isnull=True)),
        without_images=Count("id", filter=Q(images__isnull=True)),
        recent=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_attributes(scope, *, scope_filter=None, value_type=None, status=None):
    qs = _attribute_qs(scope)
    if scope_filter: qs = qs.filter(scope=scope_filter)
    if value_type: qs = qs.filter(value_type=value_type)
    if status: qs = qs.filter(status=status)
    return qs.order_by("scope", "display_order", "name", "id")


def get_attributes_by_scope(scope):
    return list(_attribute_qs(scope).values("scope").annotate(count=Count("id")).order_by("scope"))


def get_attributes_by_value_type(scope):
    return list(_attribute_qs(scope).values("value_type").annotate(count=Count("id")).order_by("value_type"))


def get_required_attributes(scope):
    return _attribute_qs(scope).filter(is_required=True).order_by("scope", "display_order", "id")


def get_filterable_attributes(scope):
    return _attribute_qs(scope).filter(is_filterable=True).order_by("scope", "display_order", "id")


def get_unused_attributes(scope):
    return _attribute_qs(scope).filter(values__isnull=True).order_by("scope", "name", "id")


def get_attributes_summary(scope):
    qs = _attribute_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        inactive=Count("id", filter=Q(status="inactive")),
        required=Count("id", filter=Q(is_required=True)),
        filterable=Count("id", filter=Q(is_filterable=True)),
        product_scoped=Count("id", filter=Q(scope="product")),
        variant_scoped=Count("id", filter=Q(scope="variant")),
        both_scoped=Count("id", filter=Q(scope="both")),
        unused=Count("id", filter=Q(values__isnull=True)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_variants(scope, *, status=None, product_id=None, is_stock_tracked=None):
    qs = _variant_qs(scope)
    if status: qs = qs.filter(status=status)
    if product_id: qs = qs.filter(product_id=product_id)
    if is_stock_tracked is not None: qs = qs.filter(is_stock_tracked=is_stock_tracked)
    return qs.order_by("product_id", "display_order", "name", "id")


def get_variants_by_status(scope):
    return list(_variant_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_variants_by_product(scope):
    return list(_variant_qs(scope).values("product_id", "product__name").annotate(count=Count("id")).order_by("-count"))


def get_default_variants(scope):
    return _variant_qs(scope).filter(is_default=True).order_by("product_id", "id")


def get_stock_tracked_variants(scope):
    return _variant_qs(scope).filter(is_stock_tracked=True).order_by("product_id", "name", "id")


def get_variants_without_sku(scope):
    return _variant_qs(scope).filter(Q(sku__isnull=True) | Q(sku="")).order_by("product_id", "name", "id")


def get_recent_variants(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _variant_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at", "id")


def get_variants_summary(scope):
    start, end = date_bounds(scope, days=30)
    qs = _variant_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        inactive=Count("id", filter=Q(status="inactive")),
        draft=Count("id", filter=Q(status="draft")),
        discontinued=Count("id", filter=Q(status="discontinued")),
        default=Count("id", filter=Q(is_default=True)),
        stock_tracked=Count("id", filter=Q(is_stock_tracked=True)),
        recent=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_images(scope, *, role=None, product_id=None, variant_id=None):
    qs = _image_qs(scope)
    if role: qs = qs.filter(role=role)
    if product_id: qs = qs.filter(product_id=product_id)
    if variant_id: qs = qs.filter(variant_id=variant_id)
    return qs.order_by("product_id", "display_order", "id")


def get_images_by_role(scope):
    return list(_image_qs(scope).values("role").annotate(count=Count("id")).order_by("role"))


def get_primary_images(scope):
    return _image_qs(scope).filter(role="primary").order_by("product_id", "id")


def get_gallery_images(scope):
    return _image_qs(scope).filter(role="gallery").order_by("product_id", "display_order", "id")


def get_images_summary(scope):
    qs = _image_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        primary=Count("id", filter=Q(role="primary")),
        gallery=Count("id", filter=Q(role="gallery")),
        thumbnail=Count("id", filter=Q(role="thumbnail")),
        technical=Count("id", filter=Q(role="technical")),
        document=Count("id", filter=Q(role="document")),
        products_with_images=Count("product_id", distinct=True),
    )
    return {k: (v or 0) for k, v in agg.items()}