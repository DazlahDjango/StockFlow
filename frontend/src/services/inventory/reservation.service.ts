import { INVENTORY_API } from "@/constants/api/inventory";
import { InventoryBaseService, type InventoryPaginatedResult, type InventoryRequestOptions } from "./base.service";
import type { StockReservation, CreateReservationPayload } from "@/types/inventory";

export class ReservationService extends InventoryBaseService {
    async list(tenantSlug: string, filters?: Record<string, unknown>, options?: InventoryRequestOptions): Promise<InventoryPaginatedResult<StockReservation>> {
        return this.requestPaginated<StockReservation>({
            method: "GET",
            url: INVENTORY_API.reservation.list(tenantSlug),
            params: filters,
        }, options);
    }

    async detail(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockReservation> {
        return this.request<StockReservation>({
            method: "GET",
            url: INVENTORY_API.reservation.detail(tenantSlug, id),
        }, options);
    }

    async create(tenantSlug: string, payload: CreateReservationPayload, options?: InventoryRequestOptions): Promise<StockReservation> {
        return this.request<StockReservation>({
            method: "POST",
            url: INVENTORY_API.reservation.list(tenantSlug),
            data: payload,
        }, options);
    }

    async release(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockReservation> {
        return this.request<StockReservation>({
            method: "POST",
            url: INVENTORY_API.reservation.release(tenantSlug, id),
        }, options);
    }

    async expire(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockReservation> {
        return this.request<StockReservation>({
            method: "POST",
            url: INVENTORY_API.reservation.expire(tenantSlug, id),
        }, options);
    }
}

export const reservationService = new ReservationService();