// frontend/src/store/store.ts

import { configureStore } from "@reduxjs/toolkit";
import { rootReducer } from "./rootReducer";
import {
    tenantListenerMiddleware,
    setUnauthorizedDispatcher
} from "./tenants";
import {
    authMiddleware,
    errorMiddleware,
    syncMiddleware
} from "./accounts";
import { warehouseMiddleware } from "./warehouse";
import {
    catalogTenantListenerMiddleware,
    catalogErrorListenerMiddleware
} from "./catalog";

export const store = configureStore({
    reducer: rootReducer,
    devTools: import.meta.env.DEV,
    middleware: (getDefaultMiddleware) =>
        getDefaultMiddleware({
            serializableCheck: {
                ignoredActions: [
                    "accounts/auth/login/rejected",
                    "accounts/auth/verifyMfa/rejected",
                    "accounts/auth/platformLogin/rejected",
                    "accounts/auth/verifyPlatformMfa/rejected",
                    "accounts/auth/logout/rejected",
                    "accounts/auth/platformLogout/rejected",
                    "accounts/auth/restore/rejected",
                    "accounts/users/fetchList/rejected",
                    "accounts/users/fetchDetail/rejected",
                    "accounts/users/create/rejected",
                    "accounts/users/update/rejected",
                    "accounts/users/delete/rejected",
                    "accounts/users/activate/rejected",
                    "accounts/users/deactivate/rejected",
                    "accounts/profile/fetch/rejected",
                    "accounts/profile/update/rejected",
                    "accounts/profile/uploadAvatar/rejected",
                    "accounts/profile/removeAvatar/rejected",
                    "accounts/preferences/fetch/rejected",
                    "accounts/preferences/update/rejected",
                    "accounts/preferences/reset/rejected",
                    "accounts/sessions/fetchList/rejected",
                    "accounts/sessions/revoke/rejected",
                    "accounts/sessions/revokeAll/rejected",
                    "accounts/mfa/fetchList/rejected",
                    "accounts/mfa/enroll/rejected",
                    "accounts/mfa/confirm/rejected",
                    "accounts/mfa/disable/rejected",
                    "accounts/mfa/removeDevice/rejected",
                    "accounts/apiKeys/fetchList/rejected",
                    "accounts/apiKeys/create/rejected",
                    "accounts/apiKeys/revoke/rejected",
                    "accounts/roles/fetchList/rejected",
                    "accounts/roles/create/rejected",
                    "accounts/roles/update/rejected",
                    "accounts/roles/delete/rejected",
                    "accounts/permissions/fetchList/rejected",
                    "accounts/invitations/send/rejected",
                    "accounts/invitations/accept/rejected",
                    "accounts/invitations/revoke/rejected",
                    "catalog/categories/fetchList/rejected",
                    "catalog/categories/fetchDetail/rejected",
                    "catalog/categories/fetchChildren/rejected",
                    "catalog/categories/create/rejected",
                    "catalog/categories/update/rejected",
                    "catalog/categories/delete/rejected",
                    "catalog/categories/activate/rejected",
                    "catalog/categories/deactivate/rejected",
                    "catalog/categories/archive/rejected",
                    "catalog/categories/restore/rejected",
                    "catalog/unitsOfMeasure/fetchList/rejected",
                    "catalog/unitsOfMeasure/fetchDetail/rejected",
                    "catalog/unitsOfMeasure/create/rejected",
                    "catalog/unitsOfMeasure/update/rejected",
                    "catalog/unitsOfMeasure/delete/rejected",
                    "catalog/unitsOfMeasure/activate/rejected",
                    "catalog/unitsOfMeasure/restore/rejected",
                    "catalog/products/fetchList/rejected",
                    "catalog/products/fetchDetail/rejected",
                    "catalog/products/fetchVariants/rejected",
                    "catalog/products/create/rejected",
                    "catalog/products/update/rejected",
                    "catalog/products/delete/rejected",
                    "catalog/products/activate/rejected",
                    "catalog/products/deactivate/rejected",
                    "catalog/products/publish/rejected",
                    "catalog/products/discontinue/rejected",
                    "catalog/products/archive/rejected",
                    "catalog/products/archiveCascade/rejected",
                    "catalog/products/restore/rejected",
                    "catalog/productAttributes/fetchList/rejected",
                    "catalog/productAttributes/fetchDetail/rejected",
                    "catalog/productAttributes/fetchValues/rejected",
                    "catalog/productAttributes/create/rejected",
                    "catalog/productAttributes/update/rejected",
                    "catalog/productAttributes/delete/rejected",
                    "catalog/productAttributes/activate/rejected",
                    "catalog/productAttributes/restore/rejected",
                    "catalog/productAttributeValues/fetchList/rejected",
                    "catalog/productAttributeValues/fetchDetail/rejected",
                    "catalog/productAttributeValues/create/rejected",
                    "catalog/productAttributeValues/update/rejected",
                    "catalog/productAttributeValues/delete/rejected",
                    "catalog/productVariants/fetchList/rejected",
                    "catalog/productVariants/fetchDetail/rejected",
                    "catalog/productVariants/create/rejected",
                    "catalog/productVariants/update/rejected",
                    "catalog/productVariants/delete/rejected",
                    "catalog/productVariants/activate/rejected",
                    "catalog/productVariants/deactivate/rejected",
                    "catalog/productVariants/archive/rejected",
                    "catalog/productVariants/restore/rejected",
                    "catalog/productImages/fetchList/rejected",
                    "catalog/productImages/fetchDetail/rejected",
                    "catalog/productImages/create/rejected",
                    "catalog/productImages/update/rejected",
                    "catalog/productImages/delete/rejected",
                    "catalog/productImages/setPrimary/rejected",
                ],
                ignoredPaths: [
                    "accounts.auth.error",
                    "accounts.users.error",
                    "accounts.profile.error",
                    "accounts.preferences.error",
                    "accounts.sessions.error",
                    "accounts.mfa.error",
                    "accounts.apiKeys.error",
                    "accounts.roles.error",
                    "accounts.permissions.error",
                    "accounts.invitations.error",
                    "catalog.categories.error",
                    "catalog.unitsOfMeasure.error",
                    "catalog.products.error",
                    "catalog.productAttributes.error",
                    "catalog.productAttributeValues.error",
                    "catalog.productVariants.error",
                    "catalog.productImages.error",
                ],
            },
        })
            .prepend(syncMiddleware)
            .prepend(tenantListenerMiddleware.middleware)
            .prepend(catalogTenantListenerMiddleware.middleware)
            .prepend(catalogErrorListenerMiddleware.middleware)
            .concat(authMiddleware)
            .concat(errorMiddleware)
            .concat(warehouseMiddleware)
});

setUnauthorizedDispatcher(store.dispatch);