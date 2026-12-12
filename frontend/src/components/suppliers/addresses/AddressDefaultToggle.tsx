// frontend/src/components/suppliers/addresses/AddressDefaultToggle.tsx

import { LuStar } from "react-icons/lu";

interface AddressDefaultToggleProps {
    isDefault: boolean;
    onToggle: () => void;
    isLoading?: boolean;
}

const AddressDefaultToggle = ({ isDefault, onToggle, isLoading }: AddressDefaultToggleProps) => {
    return (
        <button
            type="button"
            className={`sup-btn ${isDefault ? "sup-btn--secondary" : "sup-btn--ghost"}`}
            onClick={onToggle}
            disabled={isDefault || isLoading}
            title={isDefault ? "This is the default address" : "Set as default address"}
        >
            <LuStar size={16} className={isDefault ? "sup-text-warning" : "sup-text-muted"} />
            {isDefault ? "Default Address" : "Set as Default"}
        </button>
    );
};

export default AddressDefaultToggle;