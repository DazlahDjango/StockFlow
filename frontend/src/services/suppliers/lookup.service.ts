// frontend/src/services/suppliers/lookup.service.ts

import { BaseService, type RequestOptions } from "./base.service";
import { SUPPLIERS_API } from "@/constants/api/suppliers";
import type { SupplierLookupItem } from "@/types/suppliers";

export class LookupService extends BaseService {
    async lookup(tenantSlug: string, term?: string, limit = 25, options?: RequestOptions): Promise<SupplierLookupItem[]> {
        return this.request<SupplierLookupItem[]>({
            url: SUPPLIERS_API.lookup.lookup(tenantSlug),
            method: "GET",
            params: { q: term, limit },
        }, options);
    }

    async search(tenantSlug: string, term: string, limit = 25, options?: RequestOptions): Promise<SupplierLookupItem[]> {
        return this.request<SupplierLookupItem[]>({
            url: SUPPLIERS_API.lookup.search(tenantSlug),
            method: "GET",
            params: { q: term, limit },
        }, options);
    }
}

export const lookupService = new LookupService();