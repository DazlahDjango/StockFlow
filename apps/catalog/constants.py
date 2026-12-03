# apps/catalog/constants.py

from django.db import models


class CatalogStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"
    ARCHIVED = "archived", "Archived"


class ProductType(models.TextChoices):
    GOODS = "goods", "Goods"
    SERVICE = "service", "Service"
    DIGITAL = "digital", "Digital"
    BUNDLE = "bundle", "Bundle"


class ProductLifecycleStage(models.TextChoices):
    NEW = "new", "New"
    ACTIVE = "active", "Active"
    DISCONTINUED = "discontinued", "Discontinued"
    OBSOLETE = "obsolete", "Obsolete"


class AttributeValueType(models.TextChoices):
    TEXT = "text", "Text"
    NUMBER = "number", "Number"
    DECIMAL = "decimal", "Decimal"
    BOOLEAN = "boolean", "Boolean"
    DATE = "date", "Date"
    DATETIME = "datetime", "Datetime"
    SELECT = "select", "Select"
    MULTI_SELECT = "multi_select", "Multi Select"
    COLOR = "color", "Color"


class AttributeScope(models.TextChoices):
    PRODUCT = "product", "Product"
    VARIANT = "variant", "Variant"
    BOTH = "both", "Both"


class UnitOfMeasureType(models.TextChoices):
    COUNT = "count", "Count"
    WEIGHT = "weight", "Weight"
    VOLUME = "volume", "Volume"
    LENGTH = "length", "Length"
    AREA = "area", "Area"
    TIME = "time", "Time"
    PACKAGING = "packaging", "Packaging"


class ProductImageRole(models.TextChoices):
    PRIMARY = "primary", "Primary"
    GALLERY = "gallery", "Gallery"
    THUMBNAIL = "thumbnail", "Thumbnail"
    TECHNICAL = "technical", "Technical"
    DOCUMENT = "document", "Document"


class VariantStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"
    DISCONTINUED = "discontinued", "Discontinued"


class CategoryDepthLimit(models.IntegerChoices):
    DEFAULT = 5, "Default"
    EXTENDED = 10, "Extended"


CATALOG_DEFAULT_STATUS = CatalogStatus.DRAFT
CATALOG_DEFAULT_PRODUCT_TYPE = ProductType.GOODS
CATALOG_DEFAULT_UOM_TYPE = UnitOfMeasureType.COUNT
CATALOG_DEFAULT_CATEGORY_DEPTH = CategoryDepthLimit.DEFAULT
CATALOG_DEFAULT_VARIANT_STATUS = VariantStatus.DRAFT
CATALOG_DEFAULT_ATTRIBUTE_SCOPE = AttributeScope.PRODUCT

CATALOG_NAME_MAX_LENGTH = 255
CATALOG_SLUG_MAX_LENGTH = 128
CATALOG_SKU_MAX_LENGTH = 64
CATALOG_BARCODE_MAX_LENGTH = 64
CATALOG_DESCRIPTION_MAX_LENGTH = 5000
CATALOG_SHORT_DESCRIPTION_MAX_LENGTH = 500
CATALOG_UOM_CODE_MAX_LENGTH = 16
CATALOG_UOM_SYMBOL_MAX_LENGTH = 8
CATALOG_ATTRIBUTE_CODE_MAX_LENGTH = 64
CATALOG_ATTRIBUTE_VALUE_MAX_LENGTH = 512
CATALOG_IMAGE_URL_MAX_LENGTH = 1024
CATALOG_IMAGE_ALT_MAX_LENGTH = 255
CATALOG_TAG_MAX_LENGTH = 64
CATALOG_COLOR_MAX_LENGTH = 32
CATALOG_CURRENCY_MAX_LENGTH = 8
CATALOG_LOCALE_MAX_LENGTH = 16

CATALOG_SKU_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"
CATALOG_SLUG_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"
CATALOG_UOM_CODE_PATTERN = r"^[A-Za-z0-9_-]+$"
CATALOG_ATTRIBUTE_CODE_PATTERN = r"^[a-z0-9]+(?:[._-][a-z0-9]+)*$"
CATALOG_BARCODE_PATTERN = r"^[0-9A-Za-z-]+$"
CATALOG_COLOR_PATTERN = r"^#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})$"
CATALOG_CURRENCY_PATTERN = r"^[A-Z]{3}$"

CATALOG_DEFAULT_LOW_STOCK_THRESHOLD = 0
CATALOG_DEFAULT_REORDER_POINT = 0
CATALOG_DEFAULT_REORDER_QUANTITY = 0
CATALOG_MAX_IMAGES_PER_PRODUCT = 20
CATALOG_MAX_VARIANTS_PER_PRODUCT = 500
CATALOG_MAX_ATTRIBUTES_PER_SCOPE = 100
CATALOG_MAX_CATEGORY_DEPTH = CategoryDepthLimit.EXTENDED

CATALOG_AUDIT_TARGET_TYPE = "catalog"
CATALOG_SKU_REGISTRY_KEY = "catalog.sku"
CATALOG_SLUG_REGISTRY_KEY = "catalog.slug"