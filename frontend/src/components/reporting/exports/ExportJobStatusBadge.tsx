// frontend/src/components/reporting/exports/ExportJobStatusBadge.tsx

import { Clock, Loader, CheckCircle2, XCircle, Ban } from "lucide-react";
import StatusPill from "../common/StatusPill";
import { EXPORT_STATUS_LABELS } from "@/constants/api/reporting";
import type { ExportStatus } from "@/constants/api/reporting";

export interface ExportJobStatusBadgeProps {
    status: ExportStatus;
    className?: string;
}

const STATUS_TONES: Record<ExportStatus, "neutral" | "info" | "success" | "danger" | "warning"> = {
    pending: "neutral",
    running: "info",
    completed: "success",
    failed: "danger",
    cancelled: "warning",
};

const STATUS_ICONS: Record<ExportStatus, React.ReactNode> = {
    pending: <Clock size={12} />,
    running: <Loader size={12} />,
    completed: <CheckCircle2 size={12} />,
    failed: <XCircle size={12} />,
    cancelled: <Ban size={12} />,
};

const ExportJobStatusBadge = ({ status, className = "" }: ExportJobStatusBadgeProps) => (
    <StatusPill label={EXPORT_STATUS_LABELS[status] ?? status} tone={STATUS_TONES[status] ?? "neutral"} icon={STATUS_ICONS[status]} className={className} />
);

export default ExportJobStatusBadge;