// frontend/src/services/suppliers/contact.service.ts

import { BaseService, type RequestOptions } from "./base.service";
import { SUPPLIERS_API } from "@/constants/api/suppliers";
import type { SupplierContact, SupplierContactListItem, SupplierContactCreatePayload, SupplierContactUpdatePayload } from "@/types/suppliers";

export class ContactService extends BaseService {
    async list(tenantSlug: string, supplierId: number, options?: RequestOptions): Promise<SupplierContactListItem[]> {
        return this.request<SupplierContactListItem[]>({
            url: SUPPLIERS_API.contact.list(tenantSlug, supplierId),
            method: "GET",
        }, options);
    }

    async get(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierContact> {
        return this.request<SupplierContact>({
            url: SUPPLIERS_API.contact.detail(tenantSlug, supplierId, id),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, supplierId: number, payload: SupplierContactCreatePayload, options?: RequestOptions): Promise<SupplierContact> {
        return this.request<SupplierContact>({
            url: SUPPLIERS_API.contact.create(tenantSlug, supplierId),
            method: "POST",
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, supplierId: number, id: number, payload: SupplierContactUpdatePayload, options?: RequestOptions): Promise<SupplierContact> {
        return this.request<SupplierContact>({
            url: SUPPLIERS_API.contact.update(tenantSlug, supplierId, id),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<void> {
        return this.requestVoid({
            url: SUPPLIERS_API.contact.delete(tenantSlug, supplierId, id),
            method: "DELETE",
        }, options);
    }

    async restore(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierContact> {
        return this.request<SupplierContact>({
            url: SUPPLIERS_API.contact.restore(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async setPrimary(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierContact> {
        return this.request<SupplierContact>({
            url: SUPPLIERS_API.contact.setPrimary(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async unsetPrimary(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierContact> {
        return this.request<SupplierContact>({
            url: SUPPLIERS_API.contact.unsetPrimary(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }
}

export const contactService = new ContactService();