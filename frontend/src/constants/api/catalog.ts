// frontend/src/constants/api/catalog.ts

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

export const catalogTenantBase = (tenantSlug: string): string => `${API_BASE}/t/${tenantSlug}/catalog/`;

export const CATALOG_API = {
    tenant: {
        categories: (slug: string) => `${catalogTenantBase(slug)}categories/`,
        categoryDetail: (slug: string, pk: string) => `${catalogTenantBase(slug)}categories/${pk}/`,
        categoryChildren: (slug: string, pk: string) => `${catalogTenantBase(slug)}categories/${pk}/children/`,
        categoryActivate: (slug: string, pk: string) => `${catalogTenantBase(slug)}categories/${pk}/activate/`,
        categoryDeactivate: (slug: string, pk: string) => `${catalogTenantBase(slug)}categories/${pk}/deactivate/`,
        categoryArchive: (slug: string, pk: string) => `${catalogTenantBase(slug)}categories/${pk}/archive/`,
        categoryRestore: (slug: string, pk: string) => `${catalogTenantBase(slug)}categories/${pk}/restore/`,

        unitsOfMeasure: (slug: string) => `${catalogTenantBase(slug)}units-of-measure/`,
        unitOfMeasureDetail: (slug: string, pk: string) => `${catalogTenantBase(slug)}units-of-measure/${pk}/`,
        unitOfMeasureActivate: (slug: string, pk: string) => `${catalogTenantBase(slug)}units-of-measure/${pk}/activate/`,
        unitOfMeasureRestore: (slug: string, pk: string) => `${catalogTenantBase(slug)}units-of-measure/${pk}/restore/`,

        products: (slug: string) => `${catalogTenantBase(slug)}products/`,
        productDetail: (slug: string, pk: string) => `${catalogTenantBase(slug)}products/${pk}/`,
        productVariantsOfProduct: (slug: string, pk: string) => `${catalogTenantBase(slug)}products/${pk}/variants/`,
        productActivate: (slug: string, pk: string) => `${catalogTenantBase(slug)}products/${pk}/activate/`,
        productDeactivate: (slug: string, pk: string) => `${catalogTenantBase(slug)}products/${pk}/deactivate/`,
        productPublish: (slug: string, pk: string) => `${catalogTenantBase(slug)}products/${pk}/publish/`,
        productDiscontinue: (slug: string, pk: string) => `${catalogTenantBase(slug)}products/${pk}/discontinue/`,
        productArchive: (slug: string, pk: string) => `${catalogTenantBase(slug)}products/${pk}/archive/`,
        productArchiveCascade: (slug: string, pk: string) => `${catalogTenantBase(slug)}products/${pk}/archive-cascade/`,
        productRestore: (slug: string, pk: string) => `${catalogTenantBase(slug)}products/${pk}/restore/`,

        productAttributes: (slug: string) => `${catalogTenantBase(slug)}product-attributes/`,
        productAttributeDetail: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-attributes/${pk}/`,
        productAttributeValuesOfAttribute: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-attributes/${pk}/values/`,
        productAttributeActivate: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-attributes/${pk}/activate/`,
        productAttributeRestore: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-attributes/${pk}/restore/`,

        productAttributeValues: (slug: string) => `${catalogTenantBase(slug)}product-attribute-values/`,
        productAttributeValueDetail: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-attribute-values/${pk}/`,

        productVariants: (slug: string) => `${catalogTenantBase(slug)}product-variants/`,
        productVariantDetail: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-variants/${pk}/`,
        productVariantActivate: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-variants/${pk}/activate/`,
        productVariantDeactivate: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-variants/${pk}/deactivate/`,
        productVariantArchive: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-variants/${pk}/archive/`,
        productVariantRestore: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-variants/${pk}/restore/`,

        productImages: (slug: string) => `${catalogTenantBase(slug)}product-images/`,
        productImageDetail: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-images/${pk}/`,
        productImageSetPrimary: (slug: string, pk: string) => `${catalogTenantBase(slug)}product-images/${pk}/set-primary/`,
    },
} as const;

export const CATALOG_QUERY_KEYS = {
    categories: (slug: string) => ["catalog", slug, "categories"] as const,
    categoryTree: (slug: string) => ["catalog", slug, "categories", "tree"] as const,
    category: (slug: string, pk: string) => ["catalog", slug, "categories", pk] as const,
    categoryChildren: (slug: string, pk: string) => ["catalog", slug, "categories", pk, "children"] as const,
    unitsOfMeasure: (slug: string) => ["catalog", slug, "units-of-measure"] as const,
    unitOfMeasure: (slug: string, pk: string) => ["catalog", slug, "units-of-measure", pk] as const,
    products: (slug: string) => ["catalog", slug, "products"] as const,
    product: (slug: string, pk: string) => ["catalog", slug, "products", pk] as const,
    productVariantsOfProduct: (slug: string, pk: string) => ["catalog", slug, "products", pk, "variants"] as const,
    productAttributes: (slug: string) => ["catalog", slug, "product-attributes"] as const,
    productAttribute: (slug: string, pk: string) => ["catalog", slug, "product-attributes", pk] as const,
    productAttributeValuesOfAttribute: (slug: string, pk: string) => ["catalog", slug, "product-attributes", pk, "values"] as const,
    productAttributeValues: (slug: string) => ["catalog", slug, "product-attribute-values"] as const,
    productAttributeValue: (slug: string, pk: string) => ["catalog", slug, "product-attribute-values", pk] as const,
    productVariants: (slug: string) => ["catalog", slug, "product-variants"] as const,
    productVariant: (slug: string, pk: string) => ["catalog", slug, "product-variants", pk] as const,
    productImages: (slug: string) => ["catalog", slug, "product-images"] as const,
    productImage: (slug: string, pk: string) => ["catalog", slug, "product-images", pk] as const,
} as const;

export const CATALOG_STORAGE_KEYS = {
    activeCategoryId: "stockflow.catalog.active_category_id",
    productListView: "stockflow.catalog.product_list_view",
    productTableColumns: "stockflow.catalog.product_table_columns",
} as const;