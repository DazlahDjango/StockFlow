// frontend/src/components/suppliers/contacts/ContactPrimaryToggle.tsx

import { LuStar } from "react-icons/lu";

interface ContactPrimaryToggleProps {
    isPrimary: boolean;
    onToggle: () => void;
    isLoading?: boolean;
}

const ContactPrimaryToggle = ({ isPrimary, onToggle, isLoading }: ContactPrimaryToggleProps) => {
    return (
        <button
            type="button"
            className={`sup-btn ${isPrimary ? "sup-btn--secondary" : "sup-btn--ghost"}`}
            onClick={onToggle}
            disabled={isPrimary || isLoading}
            title={isPrimary ? "This is the primary contact" : "Set as primary contact"}
        >
            <LuStar size={16} className={isPrimary ? "sup-text-warning" : "sup-text-muted"} />
            {isPrimary ? "Primary Contact" : "Set as Primary"}
        </button>
    );
};

export default ContactPrimaryToggle;