// frontend/src/constants/routes/catalog.ts

export const CATALOG_ROUTES = {
    root: "catalog",
    categories: "categories",
    categoryDetail: "categories/:categoryId",
    unitsOfMeasure: "units-of-measure",
    products: "products",
    productCreate: "products/new",
    productDetail: "products/:productId",
    productEdit: "products/:productId/edit",
    productAttributes: "product-attributes",
    productAttributeDetail: "product-attributes/:attributeId",
    productVariants: "product-variants",
    productImages: "product-images",
} as const;

export const catalogPaths = {
    root: (slug: string) => `/t/${slug}/catalog`,
    categories: (slug: string) => `/t/${slug}/catalog/categories`,
    categoryDetail: (slug: string, id: string) => `/t/${slug}/catalog/categories/${id}`,
    unitsOfMeasure: (slug: string) => `/t/${slug}/catalog/units-of-measure`,
    products: (slug: string) => `/t/${slug}/catalog/products`,
    productCreate: (slug: string) => `/t/${slug}/catalog/products/new`,
    productDetail: (slug: string, id: string) => `/t/${slug}/catalog/products/${id}`,
    productEdit: (slug: string, id: string) => `/t/${slug}/catalog/products/${id}/edit`,
    productAttributes: (slug: string) => `/t/${slug}/catalog/product-attributes`,
    productAttributeDetail: (slug: string, id: string) => `/t/${slug}/catalog/product-attributes/${id}`,
    productVariants: (slug: string) => `/t/${slug}/catalog/product-variants`,
    productImages: (slug: string) => `/t/${slug}/catalog/product-images`,
} as const;