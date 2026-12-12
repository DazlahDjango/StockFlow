import { lazy } from "react";
import type { RouteObject } from "react-router-dom";
import { SUPPLIERS_ROUTES } from "@/constants/routes/suppliers";

const SuppliersPage = lazy(() => import("@/pages/suppliers/SuppliersPage"));
const SupplierCreatePage = lazy(() => import("@/pages/suppliers/SupplierCreatePage"));
const SupplierDetailPage = lazy(() => import("@/pages/suppliers/SupplierDetailPage"));
const SupplierEditPage = lazy(() => import("@/pages/suppliers/SupplierEditPage"));
const ContactsPage = lazy(() => import("@/pages/suppliers/ContactsPage"));
const AddressesPage = lazy(() => import("@/pages/suppliers/AddressesPage"));
const DocumentsPage = lazy(() => import("@/pages/suppliers/DocumentsPage"));
const BankAccountsPage = lazy(() => import("@/pages/suppliers/BankAccountsPage"));
const NotesPage = lazy(() => import("@/pages/suppliers/NotesPage"));
const CategoriesPage = lazy(() => import("@/pages/suppliers/CategoriesPage"));
const SettingsPage = lazy(() => import("@/pages/suppliers/SettingsPage"));
const QuotasPage = lazy(() => import("@/pages/suppliers/QuotasPage"));
const ImportExportPage = lazy(() => import("@/pages/suppliers/ImportExportPage"));

export const suppliersRoutes: RouteObject[] = [
    {
        path: SUPPLIERS_ROUTES.root,
        children: [
            { index: true, element: <SuppliersPage /> },
            { path: SUPPLIERS_ROUTES.create, element: <SupplierCreatePage /> },
            { path: SUPPLIERS_ROUTES.detail, element: <SupplierDetailPage /> },
            { path: SUPPLIERS_ROUTES.edit, element: <SupplierEditPage /> },
            { path: SUPPLIERS_ROUTES.contacts, element: <ContactsPage /> },
            { path: SUPPLIERS_ROUTES.addresses, element: <AddressesPage /> },
            { path: SUPPLIERS_ROUTES.documents, element: <DocumentsPage /> },
            { path: SUPPLIERS_ROUTES.bankAccounts, element: <BankAccountsPage /> },
            { path: SUPPLIERS_ROUTES.notes, element: <NotesPage /> },
            { path: SUPPLIERS_ROUTES.categories, element: <CategoriesPage /> },
            { path: SUPPLIERS_ROUTES.settings, element: <SettingsPage /> },
            { path: SUPPLIERS_ROUTES.quotas, element: <QuotasPage /> },
            { path: SUPPLIERS_ROUTES.importExport, element: <ImportExportPage /> },
        ],
    },
];