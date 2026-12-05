// frontend/src/store/catalog/slices/index.ts

export { categoryReducer, clearCategoryError, clearCategorySelected, setCategorySelected, resetCategories, fetchCategories, fetchCategoryDetail, fetchCategoryChildren, createCategory, updateCategory, deleteCategory, activateCategory, deactivateCategory, archiveCategory, restoreCategory } from "./category.slice";
export type { CategorySliceState } from "./category.slice";

export { unitOfMeasureReducer, clearUnitOfMeasureError, clearUnitOfMeasureSelected, setUnitOfMeasureSelected, resetUnitsOfMeasure, fetchUnitsOfMeasure, fetchUnitOfMeasureDetail, createUnitOfMeasure, updateUnitOfMeasure, deleteUnitOfMeasure, activateUnitOfMeasure, restoreUnitOfMeasure } from "./unitOfMeasure.slice";
export type { UnitOfMeasureSliceState } from "./unitOfMeasure.slice";

export { productReducer, clearProductError, clearProductSelected, setProductSelected, resetProducts, fetchProducts, fetchProductDetail, fetchProductVariantsOfProduct, createProduct, updateProduct, deleteProduct, activateProduct, deactivateProduct, publishProduct, discontinueProduct, archiveProduct, archiveProductCascade, restoreProduct } from "./product.slice";
export type { ProductSliceState } from "./product.slice";

export { productAttributeReducer, clearProductAttributeError, clearProductAttributeSelected, setProductAttributeSelected, resetProductAttributes, fetchProductAttributes, fetchProductAttributeDetail, fetchProductAttributeValuesOfAttribute, createProductAttribute, updateProductAttribute, deleteProductAttribute, activateProductAttribute, restoreProductAttribute } from "./productAttribute.slice";
export type { ProductAttributeSliceState } from "./productAttribute.slice";

export { productAttributeValueReducer, clearProductAttributeValueError, clearProductAttributeValueSelected, setProductAttributeValueSelected, resetProductAttributeValues, fetchProductAttributeValues, fetchProductAttributeValueDetail, createProductAttributeValue, updateProductAttributeValue, deleteProductAttributeValue } from "./productAttributeValue.slice";
export type { ProductAttributeValueSliceState } from "./productAttributeValue.slice";

export { productVariantReducer, clearProductVariantError, clearProductVariantSelected, setProductVariantSelected, resetProductVariants, fetchProductVariants, fetchProductVariantDetail, createProductVariant, updateProductVariant, deleteProductVariant, activateProductVariant, deactivateProductVariant, archiveProductVariant, restoreProductVariant } from "./productVariant.slice";
export type { ProductVariantSliceState } from "./productVariant.slice";

export { productImageReducer, clearProductImageError, clearProductImageSelected, setProductImageSelected, resetProductImages, fetchProductImages, fetchProductImageDetail, createProductImage, updateProductImage, deleteProductImage, setPrimaryProductImage } from "./productImage.slice";
export type { ProductImageSliceState } from "./productImage.slice";