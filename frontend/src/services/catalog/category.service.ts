// frontend/src/services/catalog/category.service.ts

import { CATALOG_API } from "@/constants/api/catalog";
import type {
    Category,
    CategoryCreatePayload,
    CategoryDetail,
    CategoryFilters,
    CategoryUpdatePayload,
} from "@/types/catalog";
import { CatalogBaseService, buildBaseServiceConfig, type RequestOptions } from "./base.service";

class CategoryService extends CatalogBaseService<Category, CategoryCreatePayload, CategoryUpdatePayload, CategoryFilters> {
    constructor() {
        super(buildBaseServiceConfig((tenantSlug) => CATALOG_API.tenant.categories(tenantSlug)));
    }

    async getDetail(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<CategoryDetail> {
        return this.request<CategoryDetail>({ url: CATALOG_API.tenant.categoryDetail(tenantSlug, id), method: "GET" }, options);
    }

    async listChildren(tenantSlug: string, parentId: string, options: RequestOptions = {}): Promise<Category[]> {
        const result = await this.requestPaginated<Category>(
            { url: CATALOG_API.tenant.categoryChildren(tenantSlug, parentId), method: "GET" },
            options,
        );
        return result.items;
    }

    async activate(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<CategoryDetail> {
        return this.request<CategoryDetail>({ url: CATALOG_API.tenant.categoryActivate(tenantSlug, id), method: "POST" }, options);
    }

    async deactivate(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<CategoryDetail> {
        return this.request<CategoryDetail>({ url: CATALOG_API.tenant.categoryDeactivate(tenantSlug, id), method: "POST" }, options);
    }

    async archive(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<CategoryDetail> {
        return this.request<CategoryDetail>({ url: CATALOG_API.tenant.categoryArchive(tenantSlug, id), method: "POST" }, options);
    }

    async restore(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<CategoryDetail> {
        return this.request<CategoryDetail>({ url: CATALOG_API.tenant.categoryRestore(tenantSlug, id), method: "POST" }, options);
    }
}

export const categoryService = new CategoryService();
export default categoryService;