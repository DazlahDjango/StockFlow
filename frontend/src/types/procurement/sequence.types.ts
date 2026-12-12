export type SequenceScope = "purchase_request" | "purchase_order" | "goods_receipt";

export type SequenceResetPolicy = "never" | "yearly" | "monthly" | "daily";

export interface Sequence {
    id: string;
    scope: SequenceScope;
    name: string;
    prefix: string;
    padding: number;
    step: number;
    next_value: number;
    reset_policy: SequenceResetPolicy;
    last_reset_at: string | null;
    is_active: boolean;
    metadata: Record<string, unknown> | null;
    created_at: string;
    updated_at: string;
}

export interface SequenceInput {
    scope: SequenceScope;
    name: string;
    prefix: string;
    padding?: number;
    step?: number;
    reset_policy?: SequenceResetPolicy;
    metadata?: Record<string, unknown> | null;
}

export interface SequenceUpdateInput {
    name?: string;
    prefix?: string;
    padding?: number;
    step?: number;
    reset_policy?: SequenceResetPolicy;
    is_active?: boolean;
    metadata?: Record<string, unknown> | null;
}

export interface SequenceFilters {
    scope?: SequenceScope | SequenceScope[];
    reset_policy?: SequenceResetPolicy | SequenceResetPolicy[];
    prefix?: string;
    is_active?: boolean;
    search?: string;
    created_after?: string;
    created_before?: string;
    page?: number;
    page_size?: number;
}