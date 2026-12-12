// frontend/src/store/suppliers/index.ts

import { suppliersReducers } from "./slices";
import { suppliersMiddleware } from "./middleware";

export * from "./slices";
export * from "./selectors";
export * from "./middleware";
export * from "./types";

export const suppliersReducer = suppliersReducers;
export { suppliersMiddleware };