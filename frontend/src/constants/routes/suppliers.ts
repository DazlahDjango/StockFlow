// frontend/src/constants/routes/suppliers.ts

export const SUPPLIERS_ROUTES = {
    root: "suppliers",
    create: "new",
    detail: ":id",
    edit: ":id/edit",
    contacts: ":id/contacts",
    addresses: ":id/addresses",
    documents: ":id/documents",
    bankAccounts: ":id/bank-accounts",
    notes: ":id/notes",
    categories: "categories",
    settings: "settings",
    quotas: "quotas",
    importExport: "import-export",
} as const;

export const suppliersPaths = {
    root: (slug: string) => `/t/${slug}/suppliers`,
    create: (slug: string) => `/t/${slug}/suppliers/new`,
    detail: (slug: string, id: string | number) => `/t/${slug}/suppliers/${id}`,
    edit: (slug: string, id: string | number) => `/t/${slug}/suppliers/${id}/edit`,
    contacts: (slug: string, id: string | number) => `/t/${slug}/suppliers/${id}/contacts`,
    addresses: (slug: string, id: string | number) => `/t/${slug}/suppliers/${id}/addresses`,
    documents: (slug: string, id: string | number) => `/t/${slug}/suppliers/${id}/documents`,
    bankAccounts: (slug: string, id: string | number) => `/t/${slug}/suppliers/${id}/bank-accounts`,
    notes: (slug: string, id: string | number) => `/t/${slug}/suppliers/${id}/notes`,
    categories: (slug: string) => `/t/${slug}/suppliers/categories`,
    settings: (slug: string) => `/t/${slug}/suppliers/settings`,
    quotas: (slug: string) => `/t/${slug}/suppliers/quotas`,
    importExport: (slug: string) => `/t/${slug}/suppliers/import-export`,
} as const;