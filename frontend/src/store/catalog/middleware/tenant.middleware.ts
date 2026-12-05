// frontend/src/store/catalog/middleware/tenant.middleware.ts

import { createListenerMiddleware } from "@reduxjs/toolkit";
import type { TypedStartListening } from "@reduxjs/toolkit";
import type { AppDispatch, RootState } from "@/store/types";
import {
    resetCategories,
} from "../slices/category.slice";
import {
    resetUnitsOfMeasure,
} from "../slices/unitOfMeasure.slice";
import {
    resetProducts,
} from "../slices/product.slice";
import {
    resetProductAttributes,
} from "../slices/productAttribute.slice";
import {
    resetProductAttributeValues,
} from "../slices/productAttributeValue.slice";
import {
    resetProductVariants,
} from "../slices/productVariant.slice";
import {
    resetProductImages,
} from "../slices/productImage.slice";

const TENANT_EVENT_TYPES = new Set<string>([
    "tenants/context/slugChanged",
    "tenants/session/expired",
    "auth/logout",
    "auth/logout/fulfilled",
    "auth/platformLogout/fulfilled",
    "accounts/auth/logout/fulfilled",
    "accounts/auth/platformLogout/fulfilled",
]);

const resetCatalogBundle = (dispatch: AppDispatch): void => {
    dispatch(resetCategories());
    dispatch(resetUnitsOfMeasure());
    dispatch(resetProducts());
    dispatch(resetProductAttributes());
    dispatch(resetProductAttributeValues());
    dispatch(resetProductVariants());
    dispatch(resetProductImages());
};

export const catalogTenantListenerMiddleware = createListenerMiddleware<RootState, AppDispatch>();

const startCatalogListening = catalogTenantListenerMiddleware.startListening as TypedStartListening<RootState, AppDispatch>;

startCatalogListening({
    predicate: (action): action is { type: string } => TENANT_EVENT_TYPES.has((action as { type?: string })?.type ?? ""),
    effect: async (_action, listenerApi) => {
        resetCatalogBundle(listenerApi.dispatch);
    },
});