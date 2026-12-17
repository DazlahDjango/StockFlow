import type { AxiosResponse } from "axios";
import { afterEach, describe, expect, it, vi } from "vitest";
import { inventoryApiClient } from "@/services/config/clients";
import { balanceService } from "./balance.service";

describe("inventory paginated responses", () => {
    afterEach(() => {
        vi.restoreAllMocks();
    });

    it("unwraps the API envelope around a DRF paginated response", async () => {
        const response = {
            data: {
                data: {
                    count: 1,
                    next: null,
                    previous: null,
                    results: [{ id: "balance-1" }],
                },
            },
            status: 200,
        } as AxiosResponse<unknown>;
        vi.spyOn(inventoryApiClient, "request").mockResolvedValue(response);

        const result = await balanceService.list("tenant-a");

        expect(result.items).toEqual([{ id: "balance-1" }]);
        expect(Array.isArray(result.items)).toBe(true);
        expect(result.pagination.count).toBe(1);
        expect(result.pagination.total_count).toBe(1);
        expect(result.pagination.next).toBeNull();
    });
});
