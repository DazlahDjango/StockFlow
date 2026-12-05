// frontend/src/store/catalog/index.ts

import { combineReducers } from "@reduxjs/toolkit";
import {
    categoryReducer,
    productAttributeReducer,
    productAttributeValueReducer,
    productImageReducer,
    productReducer,
    productVariantReducer,
    unitOfMeasureReducer,
} from "./slices";

export const catalogReducer = combineReducers({
    categories: categoryReducer,
    unitsOfMeasure: unitOfMeasureReducer,
    products: productReducer,
    productAttributes: productAttributeReducer,
    productAttributeValues: productAttributeValueReducer,
    productVariants: productVariantReducer,
    productImages: productImageReducer,
});

export * from "./slices";
export * from "./selectors";
export { catalogErrorListenerMiddleware, catalogTenantListenerMiddleware, classifyCatalogError, CATALOG_ERROR_EVENT } from "@/store/catalog/middleware";
export type { CatalogErrorCategory, CatalogErrorClassification } from "@/store/catalog/middleware";
export type { CatalogState, EntityState, MutationState, PaginatedState } from "./types";
export { createMutationState, createPaginatedState } from "./types";