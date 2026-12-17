import type { AxiosResponse } from "axios";
import { afterEach, describe, expect, it, vi } from "vitest";
import { salesApiClient } from "@/services/config";
import { orderService } from "./order.service";
import { reservationService } from "./reservation.service";

describe("sales paginated responses", () => {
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
                    results: [{ id: "order-1" }],
                },
            },
            status: 200,
        } as AxiosResponse<unknown>;
        vi.spyOn(salesApiClient, "request").mockResolvedValue(response);

        const result = await orderService.list("tenant-a");

        expect(result.items).toEqual([{ id: "order-1" }]);
        expect(Array.isArray(result.items)).toBe(true);
        expect(result.pagination.count).toBe(1);
        expect(result.pagination.next).toBeNull();
    });

    it("unwraps the API envelope around an array response", async () => {
        const response = {
            data: { data: [{ id: "reservation-1" }] },
            status: 200,
        } as AxiosResponse<unknown>;
        vi.spyOn(salesApiClient, "request").mockResolvedValue(response);

        const result = await reservationService.expiring("tenant-a");

        expect(result).toEqual([{ id: "reservation-1" }]);
        expect(Array.isArray(result)).toBe(true);
    });
});
