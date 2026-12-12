export type ApprovalStatus = "pending" | "approved" | "rejected" | "escalated" | "withdrawn" | "expired";

export type ApprovalDecision = "approve" | "reject" | "escalate" | "withdraw";

export type ApprovalTargetType = "purchase_request" | "purchase_order";

export interface Approval {
    id: string;
    target_type: ApprovalTargetType;
    target_id: string;
    step_order: number;
    status: ApprovalStatus;
    decision: ApprovalDecision | "";
    required_role: string;
    assigned_to: string | null;
    decided_by: string | null;
    note: string;
    due_at: string | null;
    decided_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface ApprovalListItem {
    id: string;
    target_type: ApprovalTargetType;
    target_id: string;
    step_order: number;
    status: ApprovalStatus;
    decision: ApprovalDecision | "";
    required_role: string;
    assigned_to: string | null;
    decided_by: string | null;
    due_at: string | null;
    decided_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface ApprovalDecisionInput {
    decision: ApprovalDecision;
    note?: string;
}

export interface ApprovalFilters {
    status?: ApprovalStatus | ApprovalStatus[];
    target_type?: ApprovalTargetType;
    target_id?: string;
    assigned_to?: string;
    decided_by?: string;
    required_role?: string;
    overdue?: boolean;
    created_after?: string;
    created_before?: string;
    page?: number;
    page_size?: number;
}