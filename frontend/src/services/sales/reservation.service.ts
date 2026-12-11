// frontend/src/services/sales/reservation.service.ts

import { SALES_API } from "@/constants/api/sales";
import type {
    Reservation,
    ReservationCreatePayload,
    ReservationFilters,
    ReservationListItem,
    ReservationReleasePayload,
    ReservationReserveOrderPayload,
    ReservationStatus,
} from "@/types/sales";
import { buildSalesQuery, SalesBaseService, type SalesPaginatedResult, type SalesRequestOptions } from "./base.service";

export class ReservationService extends SalesBaseService {
    async list(tenantSlug: string, filters: ReservationFilters = {}, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<ReservationListItem>> {
        return this.requestPaginated<ReservationListItem>({ url: SALES_API.reservations(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async get(tenantSlug: string, reservationId: string, options: SalesRequestOptions = {}): Promise<Reservation> {
        return this.request<Reservation>({ url: SALES_API.reservationDetail(tenantSlug, reservationId), method: "GET" }, options);
    }

    async create(tenantSlug: string, payload: ReservationCreatePayload, options: SalesRequestOptions = {}): Promise<Reservation> {
        return this.request<Reservation>({ url: SALES_API.reservations(tenantSlug), method: "POST", data: payload }, options);
    }

    async release(tenantSlug: string, reservationId: string, payload: ReservationReleasePayload = {}, options: SalesRequestOptions = {}): Promise<Reservation> {
        return this.request<Reservation>({ url: SALES_API.reservationRelease(tenantSlug, reservationId), method: "POST", data: payload }, options);
    }

    async reserveOrder(tenantSlug: string, payload: ReservationReserveOrderPayload, options: SalesRequestOptions = {}): Promise<ReservationListItem[]> {
        return this.request<ReservationListItem[]>({ url: SALES_API.reservationReserveOrder(tenantSlug), method: "POST", data: payload }, options);
    }

    async expiring(tenantSlug: string, options: SalesRequestOptions = {}): Promise<ReservationListItem[]> {
        return this.request<ReservationListItem[]>({ url: SALES_API.reservationExpiring(tenantSlug), method: "GET" }, options);
    }
}

export const reservationService = new ReservationService();

export type { ReservationStatus };