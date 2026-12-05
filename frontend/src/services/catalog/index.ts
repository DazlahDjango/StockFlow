// frontend/src/services/catalog/index.ts

export {
    CatalogApiError,
    CatalogAuthenticationError,
    CatalogCancelledError,
    CatalogConflictError,
    CatalogNetworkError,
    CatalogNotFoundError,
    CatalogPermissionError,
    CatalogRateLimitError,
    CatalogServerError,
    CatalogUnprocessableError,
    CatalogValidationError,
    isCatalogApiError,
    isCatalogAttributeRequired,
    isCatalogAttributeScopeMismatch,
    isCatalogAttributeValueTypeMismatch,
    isCatalogAuthenticationError,
    isCatalogBarcodeConflict,
    isCatalogCancelledError,
    isCatalogCategoryCycle,
    isCatalogCategoryHasChildren,
    isCatalogCategoryHasProducts,
    isCatalogConflictError,
    isCatalogImageLimitExceeded,
    isCatalogNetworkError,
    isCatalogNotFoundError,
    isCatalogPermissionError,
    isCatalogProductHasVariants,
    isCatalogProductReferenced,
    isCatalogRateLimitError,
    isCatalogServerError,
    isCatalogSkuConflict,
    isCatalogSlugConflict,
    isCatalogUnprocessableError,
    isCatalogUomInUse,
    isCatalogValidationError,
} from "./errors";
export type { ApiErrorPayload, ApiErrorResponse } from "./errors";

export { CatalogBaseService, buildBaseServiceConfig, isPaginatedResult } from "./base.service";
export type { BaseServiceConfig, PaginatedResult, PaginationMeta, RequestOptions } from "./base.service";

export { categoryService } from "./category.service";
export { unitOfMeasureService } from "./unitOfMeasure.service";
export { productService } from "./product.service";
export { productAttributeService } from "./productAttribute.service";
export { productAttributeValueService } from "./productAttributeValue.service";
export { productVariantService } from "./productVariant.service";
export { productImageService } from "./productImage.service";

export { default as categoryServiceDefault } from "./category.service";
export { default as unitOfMeasureServiceDefault } from "./unitOfMeasure.service";
export { default as productServiceDefault } from "./product.service";
export { default as productAttributeServiceDefault } from "./productAttribute.service";
export { default as productAttributeValueServiceDefault } from "./productAttributeValue.service";
export { default as productVariantServiceDefault } from "./productVariant.service";
export { default as productImageServiceDefault } from "./productImage.service";