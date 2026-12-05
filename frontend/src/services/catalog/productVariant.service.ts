// frontend/src/services/catalog/productVariant.service.ts

import { CATALOG_API } from "@/constants/api/catalog";
import type {
    ProductVariant,
    ProductVariantCreatePayload,
    ProductVariantDetail,
    ProductVariantFilters,
    ProductVariantUpdatePayload,
} from "@/types/catalog";
import { CatalogBaseService, buildBaseServiceConfig, type RequestOptions } from "./base.service";

class ProductVariantService extends CatalogBaseService<ProductVariant, ProductVariantCreatePayload, ProductVariantUpdatePayload, ProductVariantFilters> {
    constructor() {
        super(buildBaseServiceConfig((tenantSlug) => CATALOG_API.tenant.productVariants(tenantSlug)));
    }

    async getDetail(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductVariantDetail> {
        return this.request<ProductVariantDetail>({ url: CATALOG_API.tenant.productVariantDetail(tenantSlug, id), method: "GET" }, options);
    }

    async activate(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductVariantDetail> {
        return this.request<ProductVariantDetail>({ url: CATALOG_API.tenant.productVariantActivate(tenantSlug, id), method: "POST" }, options);
    }

    async deactivate(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductVariantDetail> {
        return this.request<ProductVariantDetail>({ url: CATALOG_API.tenant.productVariantDeactivate(tenantSlug, id), method: "POST" }, options);
    }

    async archive(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductVariantDetail> {
        return this.request<ProductVariantDetail>({ url: CATALOG_API.tenant.productVariantArchive(tenantSlug, id), method: "POST" }, options);
    }

    async restore(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductVariantDetail> {
        return this.request<ProductVariantDetail>({ url: CATALOG_API.tenant.productVariantRestore(tenantSlug, id), method: "POST" }, options);
    }
}

export const productVariantService = new ProductVariantService();
export default productVariantService;