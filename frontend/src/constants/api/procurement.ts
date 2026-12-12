const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

export const procurementTenantBase = (tenantSlug: string): string => `${API_BASE}/t/${tenantSlug}/procurement/`;

export const purchaseRequestBase = (tenantSlug: string, requestId: number | string): string => `${procurementTenantBase(tenantSlug)}requests/${requestId}/`;
export const purchaseOrderBase = (tenantSlug: string, orderId: number | string): string => `${procurementTenantBase(tenantSlug)}orders/${orderId}/`;
export const goodsReceiptBase = (tenantSlug: string, receiptId: number | string): string => `${procurementTenantBase(tenantSlug)}receipts/${receiptId}/`;
export const approvalBase = (tenantSlug: string, approvalId: number | string): string => `${procurementTenantBase(tenantSlug)}approvals/${approvalId}/`;
export const sequenceBase = (tenantSlug: string, sequenceId: number | string): string => `${procurementTenantBase(tenantSlug)}sequences/${sequenceId}/`;
export const supplierReferenceBase = (tenantSlug: string, referenceId: number | string): string => `${procurementTenantBase(tenantSlug)}supplier-references/${referenceId}/`;

export const PROCUREMENT_API = {
    purchaseRequest: {
        list: (slug: string) => `${procurementTenantBase(slug)}requests/`,
        detail: (slug: string, id: number | string) => `${purchaseRequestBase(slug, id)}`,
        submit: (slug: string, id: number | string) => `${purchaseRequestBase(slug, id)}submit/`,
        cancel: (slug: string, id: number | string) => `${purchaseRequestBase(slug, id)}cancel/`,
        convert: (slug: string, id: number | string) => `${purchaseRequestBase(slug, id)}convert/`,
    },
    purchaseOrder: {
        list: (slug: string) => `${procurementTenantBase(slug)}orders/`,
        detail: (slug: string, id: number | string) => `${purchaseOrderBase(slug, id)}`,
        submit: (slug: string, id: number | string) => `${purchaseOrderBase(slug, id)}submit/`,
        approve: (slug: string, id: number | string) => `${purchaseOrderBase(slug, id)}approve/`,
        reject: (slug: string, id: number | string) => `${purchaseOrderBase(slug, id)}reject/`,
        cancel: (slug: string, id: number | string) => `${purchaseOrderBase(slug, id)}cancel/`,
        close: (slug: string, id: number | string) => `${purchaseOrderBase(slug, id)}close/`,
    },
    goodsReceipt: {
        list: (slug: string) => `${procurementTenantBase(slug)}receipts/`,
        detail: (slug: string, id: number | string) => `${goodsReceiptBase(slug, id)}`,
        post: (slug: string, id: number | string) => `${goodsReceiptBase(slug, id)}post/`,
        cancel: (slug: string, id: number | string) => `${goodsReceiptBase(slug, id)}cancel/`,
        reverse: (slug: string, id: number | string) => `${goodsReceiptBase(slug, id)}reverse/`,
    },
    approval: {
        list: (slug: string) => `${procurementTenantBase(slug)}approvals/`,
        detail: (slug: string, id: number | string) => `${approvalBase(slug, id)}`,
        decide: (slug: string, id: number | string) => `${approvalBase(slug, id)}decide/`,
    },
    sequence: {
        list: (slug: string) => `${procurementTenantBase(slug)}sequences/`,
        detail: (slug: string, id: number | string) => `${sequenceBase(slug, id)}`,
        reset: (slug: string, id: number | string) => `${sequenceBase(slug, id)}reset/`,
    },
    supplierReference: {
        list: (slug: string) => `${procurementTenantBase(slug)}supplier-references/`,
        detail: (slug: string, id: number | string) => `${supplierReferenceBase(slug, id)}`,
    },
} as const;

export const PROCUREMENT_QUERY_KEYS = {
    purchaseRequests: (slug: string, filters?: Record<string, unknown>) => ["procurement", slug, "requests", filters ?? {}] as const,
    purchaseRequest: (slug: string, id: number | string) => ["procurement", slug, "requests", id] as const,
    purchaseOrders: (slug: string, filters?: Record<string, unknown>) => ["procurement", slug, "orders", filters ?? {}] as const,
    purchaseOrder: (slug: string, id: number | string) => ["procurement", slug, "orders", id] as const,
    goodsReceipts: (slug: string, filters?: Record<string, unknown>) => ["procurement", slug, "receipts", filters ?? {}] as const,
    goodsReceipt: (slug: string, id: number | string) => ["procurement", slug, "receipts", id] as const,
    approvals: (slug: string, filters?: Record<string, unknown>) => ["procurement", slug, "approvals", filters ?? {}] as const,
    approval: (slug: string, id: number | string) => ["procurement", slug, "approvals", id] as const,
    sequences: (slug: string, filters?: Record<string, unknown>) => ["procurement", slug, "sequences", filters ?? {}] as const,
    sequence: (slug: string, id: number | string) => ["procurement", slug, "sequences", id] as const,
    supplierReferences: (slug: string, filters?: Record<string, unknown>) => ["procurement", slug, "supplier-references", filters ?? {}] as const,
    supplierReference: (slug: string, id: number | string) => ["procurement", slug, "supplier-references", id] as const,
} as const;