// frontend/src/components/suppliers/notes/NoteVisibilityBadge.tsx

import type { SupplierNoteVisibility } from "@/types/suppliers";
import { LuGlobe, LuLock, LuShieldAlert } from "react-icons/lu";

interface NoteVisibilityBadgeProps {
    visibility: SupplierNoteVisibility;
}

const VISIBILITY_LABELS: Record<SupplierNoteVisibility, string> = {
    internal: "Internal",
    restricted: "Restricted",
    finance: "Finance Only",
};

const NoteVisibilityBadge = ({ visibility }: NoteVisibilityBadgeProps) => {
    const getIcon = () => {
        switch (visibility) {
            case "internal": return <LuGlobe size={12} />;
            case "restricted": return <LuLock size={12} />;
            case "finance": return <LuShieldAlert size={12} />;
            default: return null;
        }
    };

    return (
        <span className={`sup-badge sup-badge--type sup-badge--vis-${visibility}`}>
            {getIcon()}
            {VISIBILITY_LABELS[visibility] ?? visibility}
        </span>
    );
};

export default NoteVisibilityBadge;