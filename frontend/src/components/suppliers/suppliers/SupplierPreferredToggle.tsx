// frontend/src/components/suppliers/suppliers/SupplierPreferredToggle.tsx

import { LuStar } from "react-icons/lu";

interface SupplierPreferredToggleProps {
    isPreferred: boolean;
    onToggle: () => void;
    isLoading?: boolean;
}

const SupplierPreferredToggle = ({ isPreferred, onToggle, isLoading }: SupplierPreferredToggleProps) => {
    return (
        <button
            type="button"
            className={`sup-btn ${isPreferred ? "sup-btn--primary" : "sup-btn--secondary"}`}
            onClick={onToggle}
            disabled={isLoading}
        >
            <LuStar size={16} className={isPreferred ? "sup-text-warning" : ""} />
            {isPreferred ? "Preferred Supplier" : "Mark as Preferred"}
        </button>
    );
};

export default SupplierPreferredToggle;