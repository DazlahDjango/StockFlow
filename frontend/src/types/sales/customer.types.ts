// frontend/src/types/sales/customer.types.ts

export type CustomerStatus = "active" | "inactive" | "suspended" | "blacklisted" | "prospect";
export type CustomerType = "individual" | "business" | "government" | "non_profit";
export type CustomerTier = "standard" | "silver" | "gold" | "platinum" | "vip";
export type CustomerPaymentTerms = "prepaid" | "due_on_receipt" | "net_7" | "net_15" | "net_30" | "net_45" | "net_60" | "net_90" | "custom";
export type CustomerContactType = "primary" | "billing" | "shipping" | "technical" | "general" | "emergency";

export interface Customer {
    id: string;
    tenant_id: string;
    customer_number: string;
    external_reference: string;
    name: string;
    company_name: string;
    customer_type: CustomerType;
    tier: CustomerTier;
    status: CustomerStatus;
    email: string;
    phone: string;
    website: string;
    tax_identifier: string;
    registration_number: string;
    payment_terms: CustomerPaymentTerms;
    currency: string;
    credit_limit: string;
    credit_used: string;
    discount_percent: string;
    sales_rep_id: string | null;
    parent_customer_id: string | null;
    notes: string;
    tags: string[];
    metadata: Record<string, unknown>;
    blacklisted_reason: string;
    blacklisted_at: string | null;
    blacklisted_by_id: string | null;
    first_order_at: string | null;
    last_order_at: string | null;
    created_at: string;
    updated_at: string;
    created_by_id: string | null;
    updated_by_id: string | null;
}

export interface CustomerListItem {
    id: string;
    customer_number: string;
    name: string;
    company_name: string;
    customer_type: CustomerType;
    tier: CustomerTier;
    status: CustomerStatus;
    email: string;
    phone: string;
    currency: string;
    credit_limit: string;
    credit_used: string;
    sales_rep_id: string | null;
    created_at: string;
    updated_at: string;
}

export interface CustomerCreatePayload {
    name: string;
    company_name?: string;
    customer_type?: CustomerType;
    tier?: CustomerTier;
    payment_terms?: CustomerPaymentTerms;
    email?: string;
    phone?: string;
    website?: string;
    currency?: string;
    credit_limit?: string;
    discount_percent?: string;
    tax_identifier?: string;
    registration_number?: string;
    sales_rep_id?: string | null;
    parent_customer_id?: string | null;
    external_reference?: string;
    notes?: string;
    tags?: string[];
    metadata?: Record<string, unknown>;
    customer_number?: string;
}

export interface CustomerUpdatePayload {
    name?: string;
    company_name?: string;
    customer_type?: CustomerType;
    tier?: CustomerTier;
    payment_terms?: CustomerPaymentTerms;
    email?: string;
    phone?: string;
    website?: string;
    currency?: string;
    credit_limit?: string;
    discount_percent?: string;
    tax_identifier?: string;
    registration_number?: string;
    sales_rep_id?: string | null;
    external_reference?: string;
    notes?: string;
    tags?: string[];
    metadata?: Record<string, unknown>;
}

export interface CustomerBlacklistPayload {
    reason: string;
}

export interface CustomerStatusChangePayload {
    status: CustomerStatus;
    reason?: string;
}

export interface CustomerFilters {
    status?: CustomerStatus[];
    tier?: CustomerTier[];
    customer_type?: CustomerType[];
    payment_terms?: CustomerPaymentTerms[];
    currency?: string;
    sales_rep?: string;
    parent_customer_id?: string;
    search?: string;
    customer_number?: string;
    email?: string;
    phone?: string;
    min_credit_limit?: string;
    max_credit_limit?: string;
    min_credit_used?: string;
    max_credit_used?: string;
    blacklisted?: boolean;
    created_after?: string;
    created_before?: string;
}

export interface CustomerContact {
    id: string;
    tenant_id: string;
    customer_id: string;
    contact_type: CustomerContactType;
    first_name: string;
    last_name: string;
    company: string;
    job_title: string;
    email: string;
    phone: string;
    mobile: string;
    fax: string;
    notes: string;
    is_active: boolean;
    is_primary: boolean;
    receives_notifications: boolean;
    metadata: Record<string, unknown>;
    created_at: string;
    updated_at: string;
    created_by_id: string | null;
    updated_by_id: string | null;
}

export interface CustomerContactListItem {
    id: string;
    customer_id: string;
    contact_type: CustomerContactType;
    first_name: string;
    last_name: string;
    company: string;
    job_title: string;
    email: string;
    phone: string;
    mobile: string;
    is_primary: boolean;
    is_active: boolean;
    receives_notifications: boolean;
    created_at: string;
    updated_at: string;
}

export interface CustomerContactCreatePayload {
    customer_id: string;
    contact_type?: CustomerContactType;
    first_name: string;
    last_name?: string;
    company?: string;
    job_title?: string;
    email?: string;
    phone?: string;
    mobile?: string;
    fax?: string;
    is_primary?: boolean;
    receives_notifications?: boolean;
    notes?: string;
    metadata?: Record<string, unknown>;
}

export interface CustomerContactUpdatePayload {
    contact_type?: CustomerContactType;
    first_name?: string;
    last_name?: string;
    company?: string;
    job_title?: string;
    email?: string;
    phone?: string;
    mobile?: string;
    fax?: string;
    is_primary?: boolean;
    is_active?: boolean;
    receives_notifications?: boolean;
    notes?: string;
    metadata?: Record<string, unknown>;
}

export interface CustomerContactFilters {
    customer_id?: string;
    contact_type?: CustomerContactType[];
    email?: string;
    phone?: string;
    is_active?: boolean;
    is_primary?: boolean;
    receives_notifications?: boolean;
    search?: string;
    created_after?: string;
    created_before?: string;
}

export interface CustomerExportResponse {
    count: number;
    rows: CustomerListItem[];
}