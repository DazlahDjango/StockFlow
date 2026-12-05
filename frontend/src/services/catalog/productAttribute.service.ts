// frontend/src/services/catalog/productAttribute.service.ts

import { CATALOG_API } from "@/constants/api/catalog";
import type {
    ProductAttribute,
    ProductAttributeCreatePayload,
    ProductAttributeDetail,
    ProductAttributeFilters,
    ProductAttributeUpdatePayload,
    ProductAttributeValue,
} from "@/types/catalog";
import { CatalogBaseService, buildBaseServiceConfig, type RequestOptions } from "./base.service";

class ProductAttributeService extends CatalogBaseService<ProductAttribute, ProductAttributeCreatePayload, ProductAttributeUpdatePayload, ProductAttributeFilters> {
    constructor() {
        super(buildBaseServiceConfig((tenantSlug) => CATALOG_API.tenant.productAttributes(tenantSlug)));
    }

    async getDetail(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductAttributeDetail> {
        return this.request<ProductAttributeDetail>({ url: CATALOG_API.tenant.productAttributeDetail(tenantSlug, id), method: "GET" }, options);
    }

    async listValuesOfAttribute(tenantSlug: string, attributeId: string, options: RequestOptions = {}): Promise<ProductAttributeValue[]> {
        const result = await this.requestPaginated<ProductAttributeValue>(
            { url: CATALOG_API.tenant.productAttributeValuesOfAttribute(tenantSlug, attributeId), method: "GET" },
            options,
        );
        return result.items;
    }

    async activate(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductAttributeDetail> {
        return this.request<ProductAttributeDetail>({ url: CATALOG_API.tenant.productAttributeActivate(tenantSlug, id), method: "POST" }, options);
    }

    async restore(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductAttributeDetail> {
        return this.request<ProductAttributeDetail>({ url: CATALOG_API.tenant.productAttributeRestore(tenantSlug, id), method: "POST" }, options);
    }
}

export const productAttributeService = new ProductAttributeService();
export default productAttributeService;