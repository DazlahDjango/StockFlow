// frontend/src/components/sales/notes/NoteVisibilityBadge.tsx

import { SalesStatusTag } from "../common";
import type { SalesNoteVisibility } from "@/types/sales";

interface NoteVisibilityBadgeProps {
    visibility: SalesNoteVisibility;
    size?: "sm" | "md";
}

const mapping: Record<SalesNoteVisibility, { label: string; tone: "neutral" | "info" | "warning" | "success" | "danger" }> = {
    private: { label: "Private", tone: "danger" },
    team: { label: "Team", tone: "info" },
    tenant: { label: "Tenant", tone: "success" },
};

export const NoteVisibilityBadge = ({ visibility, size = "sm" }: NoteVisibilityBadgeProps) => {
    return <SalesStatusTag descriptor={mapping[visibility]} size={size} />;
};

export default NoteVisibilityBadge;