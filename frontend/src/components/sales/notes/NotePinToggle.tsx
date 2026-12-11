// frontend/src/components/sales/notes/NotePinToggle.tsx

import { Pin, PinOff } from "lucide-react";

interface NotePinToggleProps {
    isPinned: boolean;
    onToggle: () => void;
}

export const NotePinToggle = ({ isPinned, onToggle }: NotePinToggleProps) => {
    return (
        <button className="sls-icon-btn" onClick={onToggle} title={isPinned ? "Unpin Note" : "Pin Note"}>
            {isPinned ? <PinOff size={16} /> : <Pin size={16} />}
        </button>
    );
};

export default NotePinToggle;