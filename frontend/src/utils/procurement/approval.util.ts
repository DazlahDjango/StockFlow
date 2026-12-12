import type { Approval, ApprovalDecision } from "../../types/procurement";

export const orderApprovalSteps = <T extends Pick<Approval, "step_order" | "created_at">>(approvals: T[]): T[] => {
    return [...approvals].sort((a, b) => {
        if (a.step_order !== b.step_order) {
            return a.step_order - b.step_order;
        }
        return new Date(a.created_at).getTime() - new Date(b.created_at).getTime();
    });
};

export const isApprovalOverdue = (approval: Pick<Approval, "status" | "due_at">, now: Date = new Date()): boolean => {
    if (approval.status !== "pending" || !approval.due_at) {
        return false;
    }
    return new Date(approval.due_at).getTime() < now.getTime();
};

export const isApprovalDueSoon = (approval: Pick<Approval, "status" | "due_at">, thresholdHours: number = 24, now: Date = new Date()): boolean => {
    if (approval.status !== "pending" || !approval.due_at) {
        return false;
    }
    const due = new Date(approval.due_at).getTime();
    const nowMs = now.getTime();
    const diffMs = due - nowMs;
    if (diffMs < 0) {
        return false;
    }
    return diffMs <= thresholdHours * 60 * 60 * 1000;
};

export const nextApprovalStep = <T extends Pick<Approval, "status" | "step_order" | "created_at">>(approvals: T[]): T | null => {
    const pending = approvals.filter((approval) => approval.status === "pending");
    if (pending.length === 0) {
        return null;
    }
    const ordered = orderApprovalSteps(pending);
    return ordered[0] ?? null;
};

export const canDecideApproval = (approval: Pick<Approval, "status">): boolean => approval.status === "pending";

export const allowedDecisionsForApproval = (approval: Pick<Approval, "status">): ApprovalDecision[] => {
    if (approval.status !== "pending") {
        return [];
    }
    return ["approve", "reject", "escalate", "withdraw"];
};

export const summarizeApprovalQueue = (approvals: Array<Pick<Approval, "status" | "due_at">>, now: Date = new Date()): { pending: number; overdue: number; decided: number } => {
    let pending = 0;
    let overdue = 0;
    let decided = 0;
    for (const approval of approvals) {
        if (approval.status === "pending") {
            pending += 1;
            if (isApprovalOverdue(approval, now)) {
                overdue += 1;
            }
        } else if (approval.status === "approved" || approval.status === "rejected") {
            decided += 1;
        }
    }
    return { pending, overdue, decided };
};

export const hoursUntilDue = (approval: Pick<Approval, "due_at">, now: Date = new Date()): number | null => {
    if (!approval.due_at) {
        return null;
    }
    const diffMs = new Date(approval.due_at).getTime() - now.getTime();
    return Math.round(diffMs / (60 * 60 * 1000));
};