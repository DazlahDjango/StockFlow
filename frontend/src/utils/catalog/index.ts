// frontend/src/utils/catalog/index.ts

export {
    CATALOG_ATTRIBUTE_CODE_MAX_LENGTH,
    CATALOG_BARCODE_MAX_LENGTH,
    CATALOG_DECIMAL_PRECISION,
    CATALOG_DISPLAY_DIMENSION_PRECISION,
    CATALOG_DISPLAY_PRICE_PRECISION,
    CATALOG_DISPLAY_WEIGHT_PRECISION,
    CATALOG_IMAGE_ALT_MAX_LENGTH,
    CATALOG_IMAGE_URL_MAX_LENGTH,
    CATALOG_MAX_IMAGES_PER_PRODUCT,
    CATALOG_MAX_VARIANTS_PER_PRODUCT,
    CATALOG_NAME_MAX_LENGTH,
    CATALOG_SKU_MAX_LENGTH,
    CATALOG_SLUG_MAX_LENGTH,
    CATALOG_UOM_CODE_MAX_LENGTH,
} from "./constants";

export {
    addDecimals,
    decimalsEqual,
    formatDecimalForDisplay,
    isDecimalString,
    isNonNegativeDecimal,
    isPositiveDecimal,
    multiplyDecimals,
    normalizeDecimalInput,
    parseDecimal,
    subtractDecimals,
    toDecimalString,
} from "./decimals";

export {
    formatBytes,
    formatCount,
    formatDate,
    formatDateTime,
    formatDimension,
    formatDimensions,
    formatPrice,
    formatWeight,
    truncateText,
} from "./formatters";

export {
    isSlugAvailableLocally,
    isValidSlug,
    previewSlug,
    slugify,
} from "./slug";

export {
    displaySku,
    generateSkuFromName,
    isValidSku,
    normalizeSku,
    skuMatchesQuery,
} from "./sku";

export {
    buildCategoryTree,
    collectCategoryDescendantIds,
    filterCategoryTree,
    findCategoryNode,
    findCategoryPath,
    flattenCategoryTree,
    isCategoryDescendantOf,
    sortCategoryTree,
} from "./categoryTree";

export type { CatalogActor } from "./permissions";

export {
    canArchiveProducts,
    canExportCatalog,
    canManageAttributes,
    canManageCategories,
    canManageImages,
    canManageProducts,
    canManageUnitsOfMeasure,
    canManageVariants,
    canPublishProducts,
    canRestoreProducts,
    canViewCatalog,
    hasAllPolicies,
    hasAnyPolicy,
    hasPolicy,
    isCatalogPolicy,
    isCatalogPolicyDeniedError,
} from "./permissions";