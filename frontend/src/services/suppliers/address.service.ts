// frontend/src/services/suppliers/address.service.ts

import { BaseService, type RequestOptions } from "./base.service";
import { SUPPLIERS_API } from "@/constants/api/suppliers";
import type { SupplierAddress, SupplierAddressListItem, SupplierAddressCreatePayload, SupplierAddressUpdatePayload } from "@/types/suppliers";

export class AddressService extends BaseService {
    async list(tenantSlug: string, supplierId: number, options?: RequestOptions): Promise<SupplierAddressListItem[]> {
        return this.request<SupplierAddressListItem[]>({
            url: SUPPLIERS_API.address.list(tenantSlug, supplierId),
            method: "GET",
        }, options);
    }

    async get(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierAddress> {
        return this.request<SupplierAddress>({
            url: SUPPLIERS_API.address.detail(tenantSlug, supplierId, id),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, supplierId: number, payload: SupplierAddressCreatePayload, options?: RequestOptions): Promise<SupplierAddress> {
        return this.request<SupplierAddress>({
            url: SUPPLIERS_API.address.create(tenantSlug, supplierId),
            method: "POST",
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, supplierId: number, id: number, payload: SupplierAddressUpdatePayload, options?: RequestOptions): Promise<SupplierAddress> {
        return this.request<SupplierAddress>({
            url: SUPPLIERS_API.address.update(tenantSlug, supplierId, id),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<void> {
        return this.requestVoid({
            url: SUPPLIERS_API.address.delete(tenantSlug, supplierId, id),
            method: "DELETE",
        }, options);
    }

    async restore(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierAddress> {
        return this.request<SupplierAddress>({
            url: SUPPLIERS_API.address.restore(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async setDefault(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierAddress> {
        return this.request<SupplierAddress>({
            url: SUPPLIERS_API.address.setDefault(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async unsetDefault(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierAddress> {
        return this.request<SupplierAddress>({
            url: SUPPLIERS_API.address.unsetDefault(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }
}

export const addressService = new AddressService();