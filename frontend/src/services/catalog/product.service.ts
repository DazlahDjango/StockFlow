// frontend/src/services/catalog/product.service.ts

import { CATALOG_API } from "@/constants/api/catalog";
import type {
    Product,
    ProductCreatePayload,
    ProductDetail,
    ProductFilters,
    ProductUpdatePayload,
    ProductVariant,
} from "@/types/catalog";
import { CatalogBaseService, buildBaseServiceConfig, type RequestOptions } from "./base.service";

class ProductService extends CatalogBaseService<Product, ProductCreatePayload, ProductUpdatePayload, ProductFilters> {
    constructor() {
        super(buildBaseServiceConfig((tenantSlug) => CATALOG_API.tenant.products(tenantSlug)));
    }

    async getDetail(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductDetail> {
        return this.request<ProductDetail>({ url: CATALOG_API.tenant.productDetail(tenantSlug, id), method: "GET" }, options);
    }

    async listVariantsOfProduct(tenantSlug: string, productId: string, options: RequestOptions = {}): Promise<ProductVariant[]> {
        const result = await this.requestPaginated<ProductVariant>(
            { url: CATALOG_API.tenant.productVariantsOfProduct(tenantSlug, productId), method: "GET" },
            options,
        );
        return result.items;
    }

    async activate(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductDetail> {
        return this.request<ProductDetail>({ url: CATALOG_API.tenant.productActivate(tenantSlug, id), method: "POST" }, options);
    }

    async deactivate(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductDetail> {
        return this.request<ProductDetail>({ url: CATALOG_API.tenant.productDeactivate(tenantSlug, id), method: "POST" }, options);
    }

    async publish(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductDetail> {
        return this.request<ProductDetail>({ url: CATALOG_API.tenant.productPublish(tenantSlug, id), method: "POST" }, options);
    }

    async discontinue(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductDetail> {
        return this.request<ProductDetail>({ url: CATALOG_API.tenant.productDiscontinue(tenantSlug, id), method: "POST" }, options);
    }

    async archive(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductDetail> {
        return this.request<ProductDetail>({ url: CATALOG_API.tenant.productArchive(tenantSlug, id), method: "POST" }, options);
    }

    async archiveCascade(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductDetail> {
        return this.request<ProductDetail>({ url: CATALOG_API.tenant.productArchiveCascade(tenantSlug, id), method: "POST" }, options);
    }

    async restore(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductDetail> {
        return this.request<ProductDetail>({ url: CATALOG_API.tenant.productRestore(tenantSlug, id), method: "POST" }, options);
    }
}

export const productService = new ProductService();
export default productService;