import { configureStore } from "@reduxjs/toolkit";
import { afterEach, describe, expect, it, vi } from "vitest";
import warehouseService from "@/services/warehouse/warehouse.service";
import { ApiError } from "@/services/warehouse/errors";
import { fetchWarehouses, warehouseReducer } from "./warehouse.slice";

describe("warehouse error state", () => {
    afterEach(() => {
        vi.restoreAllMocks();
    });

    it("stores rejected API errors as serializable data", async () => {
        vi.spyOn(warehouseService, "list").mockRejectedValueOnce(
            new ApiError("Access denied", "permission_denied", 403),
        );
        const store = configureStore({ reducer: { warehouse: warehouseReducer } });

        await store.dispatch(fetchWarehouses({ slug: "tenant-a" }));

        const error = store.getState().warehouse.warehouses.error;
        expect(error).toEqual({
            name: "ApiError",
            message: "Access denied",
            code: "permission_denied",
            status: 403,
        });
        expect(Object.getPrototypeOf(error)).toBe(Object.prototype);
    });
});
