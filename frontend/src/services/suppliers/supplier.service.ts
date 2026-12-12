// frontend/src/services/suppliers/supplier.service.ts

import { BaseService, type PaginatedResult, type RequestOptions } from "./base.service";
import { SUPPLIERS_API } from "@/constants/api/suppliers";
import type {
    Supplier, SupplierListItem, SupplierCreatePayload, SupplierUpdatePayload, SupplierBulkUpdateEntry,
    SupplierStatusUpdatePayload, SupplierBlockPayload, SupplierTagPayload, SupplierCapabilityPayload,
    SupplierMetadataPayload, SupplierCategoryLinkPayload, SupplierSummary, SupplierFilters,
} from "@/types/suppliers";
import { buildSupplierQueryParams } from "@/utils/suppliers";

export class SupplierService extends BaseService {
    async list(tenantSlug: string, filters: SupplierFilters, options?: RequestOptions): Promise<PaginatedResult<SupplierListItem>> {
        return this.requestPaginated<SupplierListItem>({
            url: SUPPLIERS_API.supplier.list(tenantSlug),
            method: "GET",
            params: buildSupplierQueryParams(filters),
        }, options);
    }

    async get(tenantSlug: string, id: number, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({
            url: SUPPLIERS_API.supplier.detail(tenantSlug, id),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, payload: SupplierCreatePayload, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({
            url: SUPPLIERS_API.supplier.create(tenantSlug),
            method: "POST",
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, id: number, payload: SupplierUpdatePayload, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({
            url: SUPPLIERS_API.supplier.update(tenantSlug, id),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, id: number, options?: RequestOptions): Promise<void> {
        return this.requestVoid({
            url: SUPPLIERS_API.supplier.delete(tenantSlug, id),
            method: "DELETE",
        }, options);
    }

    async softDelete(tenantSlug: string, id: number, options?: RequestOptions): Promise<void> {
        return this.requestVoid({
            url: SUPPLIERS_API.supplier.softDelete(tenantSlug, id),
            method: "POST",
        }, options);
    }

    async bulkUpdate(tenantSlug: string, updates: SupplierBulkUpdateEntry[], options?: RequestOptions): Promise<Supplier[]> {
        return this.request<Supplier[]>({
            url: SUPPLIERS_API.supplier.bulkUpdate(tenantSlug),
            method: "POST",
            data: { updates },
        }, options);
    }

    async changeStatus(tenantSlug: string, id: number, payload: SupplierStatusUpdatePayload, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({
            url: SUPPLIERS_API.supplier.changeStatus(tenantSlug, id),
            method: "POST",
            data: payload,
        }, options);
    }

    async activate(tenantSlug: string, id: number, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.activate(tenantSlug, id), method: "POST" }, options);
    }

    async deactivate(tenantSlug: string, id: number, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.deactivate(tenantSlug, id), method: "POST" }, options);
    }

    async block(tenantSlug: string, id: number, payload: SupplierBlockPayload, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.block(tenantSlug, id), method: "POST", data: payload }, options);
    }

    async unblock(tenantSlug: string, id: number, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.unblock(tenantSlug, id), method: "POST" }, options);
    }

    async archive(tenantSlug: string, id: number, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.archive(tenantSlug, id), method: "POST" }, options);
    }

    async restore(tenantSlug: string, id: number, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.restore(tenantSlug, id), method: "POST" }, options);
    }

    async setPreferred(tenantSlug: string, id: number, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.setPreferred(tenantSlug, id), method: "POST" }, options);
    }

    async unsetPreferred(tenantSlug: string, id: number, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.unsetPreferred(tenantSlug, id), method: "POST" }, options);
    }

    async addCapability(tenantSlug: string, id: number, payload: SupplierCapabilityPayload, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.addCapability(tenantSlug, id), method: "POST", data: payload }, options);
    }

    async removeCapability(tenantSlug: string, id: number, payload: SupplierCapabilityPayload, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.removeCapability(tenantSlug, id), method: "POST", data: payload }, options);
    }

    async addTag(tenantSlug: string, id: number, payload: SupplierTagPayload, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.addTag(tenantSlug, id), method: "POST", data: payload }, options);
    }

    async removeTag(tenantSlug: string, id: number, payload: SupplierTagPayload, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.removeTag(tenantSlug, id), method: "POST", data: payload }, options);
    }

    async setMetadata(tenantSlug: string, id: number, payload: SupplierMetadataPayload, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.setMetadata(tenantSlug, id), method: "POST", data: payload }, options);
    }

    async linkCategories(tenantSlug: string, id: number, payload: SupplierCategoryLinkPayload, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.linkCategories(tenantSlug, id), method: "POST", data: payload }, options);
    }

    async unlinkCategories(tenantSlug: string, id: number, payload: SupplierCategoryLinkPayload, options?: RequestOptions): Promise<Supplier> {
        return this.request<Supplier>({ url: SUPPLIERS_API.supplier.unlinkCategories(tenantSlug, id), method: "POST", data: payload }, options);
    }

    async search(tenantSlug: string, term: string, limit = 25, options?: RequestOptions): Promise<SupplierListItem[]> {
        return this.request<SupplierListItem[]>({
            url: SUPPLIERS_API.supplier.search(tenantSlug),
            method: "GET",
            params: { q: term, limit },
        }, options);
    }

    async getSummary(tenantSlug: string, id: number, options?: RequestOptions): Promise<SupplierSummary> {
        return this.request<SupplierSummary>({
            url: SUPPLIERS_API.lookup.summary(tenantSlug, id),
            method: "GET",
        }, options);
    }
}

export const supplierService = new SupplierService();