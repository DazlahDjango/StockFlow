// frontend/src/store/sales/middleware/index.ts

import type { Middleware } from "@reduxjs/toolkit";
import { salesListenerMiddleware } from "./sales.middleware";
import { salesErrorMiddleware } from "./error.middleware";

export { salesListenerMiddleware } from "./sales.middleware";
export { salesErrorMiddleware, classifySalesError } from "./error.middleware";

export const salesMiddleware: Middleware[] = [
    salesListenerMiddleware.middleware,
    salesErrorMiddleware,
];