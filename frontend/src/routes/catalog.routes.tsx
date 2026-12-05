// frontend/src/routes/catalog.routes.tsx

import { Navigate, type RouteObject } from "react-router-dom";
import { CATALOG_ROUTES } from "@/constants/routes/catalog";

// Pages
import CategoriesPage from "@/pages/catalog/CategoriesPage";
import CategoryDetailPage from "@/pages/catalog/CategoryDetailPage";
import UnitsOfMeasurePage from "@/pages/catalog/UnitsOfMeasurePage";
import ProductsPage from "@/pages/catalog/ProductsPage";
import ProductCreatePage from "@/pages/catalog/ProductCreatePage";
import ProductDetailPage from "@/pages/catalog/ProductDetailPage";
import ProductEditPage from "@/pages/catalog/ProductEditPage";
import ProductAttributesPage from "@/pages/catalog/ProductAttributesPage";
import ProductAttributeDetailPage from "@/pages/catalog/ProductAttributeDetailPage";
import ProductVariantsPage from "@/pages/catalog/ProductVariantsPage";
import ProductImagesPage from "@/pages/catalog/ProductImagesPage";

export const catalogRoutes: RouteObject[] = [
    {
        path: CATALOG_ROUTES.root,
        children: [
            { index: true, element: <Navigate to={CATALOG_ROUTES.products} replace /> },

            // Categories
            { path: CATALOG_ROUTES.categories, element: <CategoriesPage /> },
            { path: CATALOG_ROUTES.categoryDetail, element: <CategoryDetailPage /> },

            // Units of Measure
            { path: CATALOG_ROUTES.unitsOfMeasure, element: <UnitsOfMeasurePage /> },

            // Products
            { path: CATALOG_ROUTES.products, element: <ProductsPage /> },
            { path: CATALOG_ROUTES.productCreate, element: <ProductCreatePage /> },
            { path: CATALOG_ROUTES.productDetail, element: <ProductDetailPage /> },
            { path: CATALOG_ROUTES.productEdit, element: <ProductEditPage /> },

            // Attributes
            { path: CATALOG_ROUTES.productAttributes, element: <ProductAttributesPage /> },
            { path: CATALOG_ROUTES.productAttributeDetail, element: <ProductAttributeDetailPage /> },

            // Variants & Images (Global views)
            { path: CATALOG_ROUTES.productVariants, element: <ProductVariantsPage /> },
            { path: CATALOG_ROUTES.productImages, element: <ProductImagesPage /> },
        ],
    },
];