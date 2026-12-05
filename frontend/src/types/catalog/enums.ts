// frontend/src/types/catalog/enums.ts

export const CatalogStatus = { DRAFT: "draft", ACTIVE: "active", INACTIVE: "inactive", ARCHIVED: "archived" } as const;
export type CatalogStatus = (typeof CatalogStatus)[keyof typeof CatalogStatus];

export const ProductType = { GOODS: "goods", SERVICE: "service", DIGITAL: "digital", BUNDLE: "bundle" } as const;
export type ProductType = (typeof ProductType)[keyof typeof ProductType];

export const ProductLifecycleStage = { NEW: "new", ACTIVE: "active", DISCONTINUED: "discontinued", OBSOLETE: "obsolete" } as const;
export type ProductLifecycleStage = (typeof ProductLifecycleStage)[keyof typeof ProductLifecycleStage];

export const AttributeValueType = { TEXT: "text", NUMBER: "number", DECIMAL: "decimal", BOOLEAN: "boolean", DATE: "date", DATETIME: "datetime", SELECT: "select", MULTI_SELECT: "multi_select", COLOR: "color" } as const;
export type AttributeValueType = (typeof AttributeValueType)[keyof typeof AttributeValueType];

export const AttributeScope = { PRODUCT: "product", VARIANT: "variant", BOTH: "both" } as const;
export type AttributeScope = (typeof AttributeScope)[keyof typeof AttributeScope];

export const UnitOfMeasureType = { COUNT: "count", WEIGHT: "weight", VOLUME: "volume", LENGTH: "length", AREA: "area", TIME: "time", PACKAGING: "packaging" } as const;
export type UnitOfMeasureType = (typeof UnitOfMeasureType)[keyof typeof UnitOfMeasureType];

export const ProductImageRole = { PRIMARY: "primary", GALLERY: "gallery", THUMBNAIL: "thumbnail", TECHNICAL: "technical", DOCUMENT: "document" } as const;
export type ProductImageRole = (typeof ProductImageRole)[keyof typeof ProductImageRole];

export const VariantStatus = { DRAFT: "draft", ACTIVE: "active", INACTIVE: "inactive", DISCONTINUED: "discontinued" } as const;
export type VariantStatus = (typeof VariantStatus)[keyof typeof VariantStatus];