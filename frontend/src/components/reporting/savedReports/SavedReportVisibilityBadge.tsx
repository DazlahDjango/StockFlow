// frontend/src/components/reporting/savedReports/SavedReportVisibilityBadge.tsx

import { Lock, Users, Building2 } from "lucide-react";
import StatusPill from "../common/StatusPill";
import { SAVED_REPORT_VISIBILITY_LABELS } from "@/constants/api/reporting";
import type { SavedReportVisibility } from "@/constants/api/reporting";

export interface SavedReportVisibilityBadgeProps {
    visibility: SavedReportVisibility;
    className?: string;
}

const VISIBILITY_TONES: Record<SavedReportVisibility, "neutral" | "info" | "violet"> = {
    private: "neutral",
    role: "info",
    tenant: "violet",
};

const VISIBILITY_ICONS: Record<SavedReportVisibility, React.ReactNode> = {
    private: <Lock size={12} />,
    role: <Users size={12} />,
    tenant: <Building2 size={12} />,
};

const SavedReportVisibilityBadge = ({ visibility, className = "" }: SavedReportVisibilityBadgeProps) => (
    <StatusPill
        label={SAVED_REPORT_VISIBILITY_LABELS[visibility] ?? visibility}
        tone={VISIBILITY_TONES[visibility] ?? "neutral"}
        icon={VISIBILITY_ICONS[visibility]}
        className={className}
    />
);

export default SavedReportVisibilityBadge;