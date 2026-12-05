// frontend/src/store/catalog/middleware/error.middleware.ts

import { createListenerMiddleware } from "@reduxjs/toolkit";
import type { TypedStartListening } from "@reduxjs/toolkit";
import type { AppDispatch, RootState } from "@/store/types";
import {
    CatalogApiError,
    isCatalogApiError,
    isCatalogPermissionError,
    isCatalogRateLimitError,
    isCatalogUnprocessableError,
    isCatalogValidationError,
} from "@/services/catalog";
import {
    fetchCategories,
    fetchCategoryDetail,
    fetchCategoryChildren,
    createCategory,
    updateCategory,
    deleteCategory,
    activateCategory,
    deactivateCategory,
    archiveCategory,
    restoreCategory,
} from "../slices/category.slice";
import {
    fetchUnitsOfMeasure,
    fetchUnitOfMeasureDetail,
    createUnitOfMeasure,
    updateUnitOfMeasure,
    deleteUnitOfMeasure,
    activateUnitOfMeasure,
    restoreUnitOfMeasure,
} from "../slices/unitOfMeasure.slice";
import {
    fetchProducts,
    fetchProductDetail,
    fetchProductVariantsOfProduct,
    createProduct,
    updateProduct,
    deleteProduct,
    activateProduct,
    deactivateProduct,
    publishProduct,
    discontinueProduct,
    archiveProduct,
    archiveProductCascade,
    restoreProduct,
} from "../slices/product.slice";
import {
    fetchProductAttributes,
    fetchProductAttributeDetail,
    fetchProductAttributeValuesOfAttribute,
    createProductAttribute,
    updateProductAttribute,
    deleteProductAttribute,
    activateProductAttribute,
    restoreProductAttribute,
} from "../slices/productAttribute.slice";
import {
    fetchProductAttributeValues,
    fetchProductAttributeValueDetail,
    createProductAttributeValue,
    updateProductAttributeValue,
    deleteProductAttributeValue,
} from "../slices/productAttributeValue.slice";
import {
    fetchProductVariants,
    fetchProductVariantDetail,
    createProductVariant,
    updateProductVariant,
    deleteProductVariant,
    activateProductVariant,
    deactivateProductVariant,
    archiveProductVariant,
    restoreProductVariant,
} from "../slices/productVariant.slice";
import {
    fetchProductImages,
    fetchProductImageDetail,
    createProductImage,
    updateProductImage,
    deleteProductImage,
    setPrimaryProductImage,
} from "../slices/productImage.slice";

export type CatalogErrorCategory =
    | "validation"
    | "conflict"
    | "permission"
    | "not_found"
    | "rate_limit"
    | "unprocessable"
    | "network"
    | "unknown";

export interface CatalogErrorClassification {
    category: CatalogErrorCategory;
    code: string;
    message: string;
    status: number;
    recoverable: boolean;
    fieldErrors: Record<string, string[]> | null;
}

export const classifyCatalogError = (error: CatalogApiError | null | undefined): CatalogErrorClassification | null => {
    if (!error) return null;

    const base = {
        category: "unknown" as CatalogErrorCategory,
        code: error.code,
        message: error.message,
        status: error.status,
        recoverable: false,
        fieldErrors: null as Record<string, string[]> | null
    };

    switch (error.code) {
        case "catalog_sku_already_exists":
            return { ...base, category: "conflict", recoverable: true, fieldErrors: { sku: [error.message] } };
        case "catalog_slug_already_exists":
            return { ...base, category: "conflict", recoverable: true, fieldErrors: { slug: [error.message] } };
        case "catalog_barcode_already_exists":
            return { ...base, category: "conflict", recoverable: true, fieldErrors: { barcode: [error.message] } };
        case "catalog_category_cycle":
            return { ...base, category: "conflict", recoverable: true, fieldErrors: { parent: [error.message] } };
        case "catalog_category_has_children":
        case "catalog_category_has_products":
        case "catalog_product_has_variants":
        case "catalog_product_referenced":
        case "catalog_uom_in_use":
            return { ...base, category: "conflict", recoverable: true };
        case "catalog_attribute_required":
        case "catalog_attribute_scope_mismatch":
        case "catalog_attribute_value_type_mismatch":
        case "catalog_image_limit_exceeded":
            return { ...base, category: "unprocessable", recoverable: true };
    }

    if (isCatalogValidationError(error)) {
        return { ...base, category: "validation", recoverable: true, fieldErrors: error.fieldErrors };
    }
    if (isCatalogUnprocessableError(error)) {
        return { ...base, category: "unprocessable", recoverable: true };
    }
    if (isCatalogPermissionError(error)) {
        return { ...base, category: "permission", recoverable: false };
    }
    if (isCatalogRateLimitError(error)) {
        return { ...base, category: "rate_limit", recoverable: true };
    }

    const remaining = error as CatalogApiError;

    if (remaining.status === 404) {
        return { ...base, category: "not_found", recoverable: false };
    }
    if (remaining.status === 0) {
        return { ...base, category: "network", recoverable: true };
    }

    return base;
};

const CATALOG_THUNKS = [
    fetchCategories, fetchCategoryDetail, fetchCategoryChildren, createCategory, updateCategory, deleteCategory, activateCategory, deactivateCategory, archiveCategory, restoreCategory,
    fetchUnitsOfMeasure, fetchUnitOfMeasureDetail, createUnitOfMeasure, updateUnitOfMeasure, deleteUnitOfMeasure, activateUnitOfMeasure, restoreUnitOfMeasure,
    fetchProducts, fetchProductDetail, fetchProductVariantsOfProduct, createProduct, updateProduct, deleteProduct, activateProduct, deactivateProduct, publishProduct, discontinueProduct, archiveProduct, archiveProductCascade, restoreProduct,
    fetchProductAttributes, fetchProductAttributeDetail, fetchProductAttributeValuesOfAttribute, createProductAttribute, updateProductAttribute, deleteProductAttribute, activateProductAttribute, restoreProductAttribute,
    fetchProductAttributeValues, fetchProductAttributeValueDetail, createProductAttributeValue, updateProductAttributeValue, deleteProductAttributeValue,
    fetchProductVariants, fetchProductVariantDetail, createProductVariant, updateProductVariant, deleteProductVariant, activateProductVariant, deactivateProductVariant, archiveProductVariant, restoreProductVariant,
    fetchProductImages, fetchProductImageDetail, createProductImage, updateProductImage, deleteProductImage, setPrimaryProductImage
] as const;

export const catalogErrorListenerMiddleware = createListenerMiddleware<RootState, AppDispatch>();

const startErrorListening = catalogErrorListenerMiddleware.startListening as TypedStartListening<RootState, AppDispatch>;

for (const thunk of CATALOG_THUNKS) {
    startErrorListening({
        actionCreator: thunk.rejected,
        effect: async (action, listenerApi) => {
            const payload = action.payload;
            if (!isCatalogApiError(payload)) return;
            const classified = classifyCatalogError(payload);
            if (!classified) return;
            if (typeof window !== "undefined") {
                window.dispatchEvent(new CustomEvent("catalog:error", { detail: { ...classified, actionType: action.type, requestId: action.meta.requestId } }));
            }
            listenerApi.dispatch({ type: "catalog/error/observed", payload: { ...classified, actionType: action.type } });
        },
    });
}

export const CATALOG_ERROR_EVENT = "catalog:error";