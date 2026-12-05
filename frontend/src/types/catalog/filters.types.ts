// frontend/src/types/catalog/filters.types.ts

import type { CategoryFilters } from "./category.types";
import type { ProductFilters } from "./product.types";
import type { ProductAttributeFilters, ProductAttributeValueFilters } from "./productAttribute.types";
import type { ProductImageFilters } from "./productImage.types";
import type { ProductVariantFilters } from "./productVariant.types";
import type { UnitOfMeasureFilters } from "./unitOfMeasure.types";

export type CatalogFilterMap = {
    categories: CategoryFilters;
    unitsOfMeasure: UnitOfMeasureFilters;
    products: ProductFilters;
    productAttributes: ProductAttributeFilters;
    productAttributeValues: ProductAttributeValueFilters;
    productVariants: ProductVariantFilters;
    productImages: ProductImageFilters;
};

export type CatalogFilterKey = keyof CatalogFilterMap;

export type CatalogFilterParams<K extends CatalogFilterKey> = CatalogFilterMap[K];