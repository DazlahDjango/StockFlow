import { lazy } from "react";
import { Navigate, type RouteObject } from "react-router-dom";
import { CATALOG_ROUTES } from "@/constants/routes/catalog";

const CategoriesPage = lazy(() => import("@/pages/catalog/CategoriesPage"));
const CategoryDetailPage = lazy(() => import("@/pages/catalog/CategoryDetailPage"));
const UnitsOfMeasurePage = lazy(() => import("@/pages/catalog/UnitsOfMeasurePage"));
const ProductsPage = lazy(() => import("@/pages/catalog/ProductsPage"));
const ProductCreatePage = lazy(() => import("@/pages/catalog/ProductCreatePage"));
const ProductDetailPage = lazy(() => import("@/pages/catalog/ProductDetailPage"));
const ProductEditPage = lazy(() => import("@/pages/catalog/ProductEditPage"));
const ProductAttributesPage = lazy(() => import("@/pages/catalog/ProductAttributesPage"));
const ProductAttributeDetailPage = lazy(() => import("@/pages/catalog/ProductAttributeDetailPage"));
const ProductVariantsPage = lazy(() => import("@/pages/catalog/ProductVariantsPage"));
const ProductImagesPage = lazy(() => import("@/pages/catalog/ProductImagesPage"));

export const catalogRoutes: RouteObject[] = [
    {
        path: CATALOG_ROUTES.root,
        children: [
            { index: true, element: <Navigate to={CATALOG_ROUTES.products} replace /> },
            { path: CATALOG_ROUTES.categories, element: <CategoriesPage /> },
            { path: CATALOG_ROUTES.categoryDetail, element: <CategoryDetailPage /> },
            { path: CATALOG_ROUTES.unitsOfMeasure, element: <UnitsOfMeasurePage /> },
            { path: CATALOG_ROUTES.products, element: <ProductsPage /> },
            { path: CATALOG_ROUTES.productCreate, element: <ProductCreatePage /> },
            { path: CATALOG_ROUTES.productDetail, element: <ProductDetailPage /> },
            { path: CATALOG_ROUTES.productEdit, element: <ProductEditPage /> },
            { path: CATALOG_ROUTES.productAttributes, element: <ProductAttributesPage /> },
            { path: CATALOG_ROUTES.productAttributeDetail, element: <ProductAttributeDetailPage /> },
            { path: CATALOG_ROUTES.productVariants, element: <ProductVariantsPage /> },
            { path: CATALOG_ROUTES.productImages, element: <ProductImagesPage /> },
        ],
    },
];