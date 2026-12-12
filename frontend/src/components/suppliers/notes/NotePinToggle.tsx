// frontend/src/components/suppliers/notes/NotePinToggle.tsx

import { LuPin, LuPinOff } from "react-icons/lu";

interface NotePinToggleProps {
    isPinned: boolean;
    onToggle: () => void;
    isLoading?: boolean;
}

const NotePinToggle = ({ isPinned, onToggle, isLoading }: NotePinToggleProps) => {
    return (
        <button
            type="button"
            className={`sup-btn ${isPinned ? "sup-btn--secondary" : "sup-btn--ghost"}`}
            onClick={onToggle}
            disabled={isLoading}
            title={isPinned ? "Unpin note" : "Pin note to top"}
        >
            {isPinned ? <LuPinOff size={16} /> : <LuPin size={16} />}
            {isPinned ? "Pinned" : "Pin Note"}
        </button>
    );
};

export default NotePinToggle;