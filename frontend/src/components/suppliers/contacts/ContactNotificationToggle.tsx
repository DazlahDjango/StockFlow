// frontend/src/components/suppliers/contacts/ContactNotificationToggle.tsx

import { LuBell, LuBellOff } from "react-icons/lu";

interface ContactNotificationToggleProps {
    enabled: boolean;
    onToggle: () => void;
    isLoading?: boolean;
}

const ContactNotificationToggle = ({ enabled, onToggle, isLoading }: ContactNotificationToggleProps) => {
    return (
        <button
            type="button"
            className={`sup-btn ${enabled ? "sup-btn--secondary" : "sup-btn--ghost"}`}
            onClick={onToggle}
            disabled={isLoading}
            title={enabled ? "Disable notifications" : "Enable notifications"}
        >
            {enabled ? <LuBell size={16} /> : <LuBellOff size={16} />}
            {enabled ? "Receives Notifications" : "Notifications Disabled"}
        </button>
    );
};

export default ContactNotificationToggle;