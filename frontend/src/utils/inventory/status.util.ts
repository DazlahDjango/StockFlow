import type { TransferStatus, AdjustmentStatus, CountStatus, ReservationStatus } from "../../types/inventory";

export const getTransferStatusColor = (status: TransferStatus): string => {
    switch (status) {
        case "draft": return "gray";
        case "pending": return "yellow";
        case "approved": return "blue";
        case "in_transit": return "purple";
        case "completed": return "green";
        case "cancelled": return "red";
        default: return "gray";
    }
};

export const getAdjustmentStatusColor = (status: AdjustmentStatus): string => {
    switch (status) {
        case "draft": return "gray";
        case "pending_approval": return "yellow";
        case "approved": return "blue";
        case "posted": return "green";
        case "rejected": return "red";
        case "cancelled": return "gray";
        default: return "gray";
    }
};

export const getCountStatusColor = (status: CountStatus): string => {
    switch (status) {
        case "open": return "blue";
        case "submitted": return "yellow";
        case "reviewed": return "purple";
        case "posted": return "green";
        case "cancelled": return "red";
        default: return "gray";
    }
};

export const getReservationStatusColor = (status: ReservationStatus): string => {
    switch (status) {
        case "active": return "green";
        case "committed": return "blue";
        case "released": return "gray";
        case "expired": return "red";
        default: return "gray";
    }
};