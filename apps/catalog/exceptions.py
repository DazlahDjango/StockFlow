# apps/catalog/exceptions.py

from apps.common.exceptions import DomainError


class CatalogError(DomainError):
    code = "catalog_error"
    default_message = "Catalog operation failed."


class CatalogValidationError(CatalogError, DomainError):
    code = "catalog_validation_error"
    default_message = "Catalog validation failed."


class CatalogPermissionDenied(CatalogError):
    code = "catalog_permission_denied"
    default_message = "You do not have permission to perform this catalog action."


class CatalogNotFoundError(CatalogError):
    code = "catalog_not_found"
    default_message = "Catalog resource not found."


class CatalogConflictError(CatalogError):
    code = "catalog_conflict"
    default_message = "Catalog resource conflicts with existing data."


class CatalogStateError(CatalogError):
    code = "catalog_state_error"
    default_message = "Catalog resource is not in a valid state for this operation."


class CategoryError(CatalogError):
    code = "catalog_category_error"
    default_message = "Category operation failed."


class CategoryNotFoundError(CategoryError):
    code = "catalog_category_not_found"
    default_message = "Category not found."


class CategoryCycleError(CategoryError):
    code = "catalog_category_cycle"
    default_message = "Category hierarchy would create a cycle."


class CategoryDepthExceededError(CategoryError):
    code = "catalog_category_depth_exceeded"
    default_message = "Category depth exceeds the tenant allowed limit."


class CategoryHasChildrenError(CategoryError):
    code = "catalog_category_has_children"
    default_message = "Category cannot be removed while it has active children."


class CategoryHasProductsError(CategoryError):
    code = "catalog_category_has_products"
    default_message = "Category cannot be removed while it has active products."


class UnitOfMeasureError(CatalogError):
    code = "catalog_uom_error"
    default_message = "Unit of measure operation failed."


class UnitOfMeasureNotFoundError(UnitOfMeasureError):
    code = "catalog_uom_not_found"
    default_message = "Unit of measure not found."


class UnitOfMeasureInUseError(UnitOfMeasureError):
    code = "catalog_uom_in_use"
    default_message = "Unit of measure cannot be removed while products reference it."


class ProductError(CatalogError):
    code = "catalog_product_error"
    default_message = "Product operation failed."


class ProductNotFoundError(ProductError):
    code = "catalog_product_not_found"
    default_message = "Product not found."


class ProductImmutableError(ProductError):
    code = "catalog_product_immutable"
    default_message = "Product is locked and cannot be modified."


class ProductReferencedError(ProductError):
    code = "catalog_product_referenced"
    default_message = "Product is referenced by dependent records."


class ProductHasVariantsError(ProductError):
    code = "catalog_product_has_variants"
    default_message = "Product cannot be removed while it has active variants."


class ProductVariantInvalidError(ProductError):
    code = "catalog_product_variant_invalid"
    default_message = "Product variant does not belong to the given product."


class SkuAlreadyExistsError(CatalogConflictError):
    code = "catalog_sku_already_exists"
    default_message = "SKU already exists within this tenant."


class SlugAlreadyExistsError(CatalogConflictError):
    code = "catalog_slug_already_exists"
    default_message = "Slug already exists within this tenant."


class BarcodeAlreadyExistsError(CatalogConflictError):
    code = "catalog_barcode_already_exists"
    default_message = "Barcode already exists within this tenant."


class ProductAttributeError(CatalogError):
    code = "catalog_attribute_error"
    default_message = "Product attribute operation failed."


class ProductAttributeNotFoundError(ProductAttributeError):
    code = "catalog_attribute_not_found"
    default_message = "Product attribute not found."


class ProductAttributeValueError(ProductAttributeError):
    code = "catalog_attribute_value_error"
    default_message = "Product attribute value operation failed."


class AttributeScopeMismatchError(ProductAttributeValueError):
    code = "catalog_attribute_scope_mismatch"
    default_message = "Attribute scope does not match the target (product or variant)."


class AttributeRequiredError(ProductAttributeValueError):
    code = "catalog_attribute_required"
    default_message = "Required attribute value is missing."


class AttributeValueTypeMismatchError(ProductAttributeValueError):
    code = "catalog_attribute_value_type_mismatch"
    default_message = "Attribute value does not match the attribute value type."


class ProductVariantError(CatalogError):
    code = "catalog_variant_error"
    default_message = "Product variant operation failed."


class ProductVariantNotFoundError(ProductVariantError):
    code = "catalog_variant_not_found"
    default_message = "Product variant not found."


class ProductImageError(CatalogError):
    code = "catalog_image_error"
    default_message = "Product image operation failed."


class ProductImageNotFoundError(ProductImageError):
    code = "catalog_image_not_found"
    default_message = "Product image not found."


class ProductImageLimitError(ProductImageError):
    code = "catalog_image_limit_exceeded"
    default_message = "Product image limit exceeded for this tenant."


class PrimaryImageConflictError(ProductImageError):
    code = "catalog_primary_image_conflict"
    default_message = "Another primary image already exists for this product."


class CatalogIntegrityError(CatalogError):
    code = "catalog_integrity_error"
    default_message = "Catalog integrity check failed."