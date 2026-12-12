// frontend/src/components/suppliers/suppliers/SupplierHeader.tsx

import type { Supplier } from "@/types/suppliers";
import { SupplierStatusBadge, SupplierRiskBadge, SupplierAvatar, SupplierCodeCopyButton } from "../common";
import { LuPencil, LuEllipsis, LuStar } from "react-icons/lu";

interface SupplierHeaderProps {
    supplier: Supplier;
    onEditClick?: () => void;
    onMenuClick?: () => void;
    onPreferredToggle?: () => void;
}

const SupplierHeader = ({ supplier, onEditClick, onMenuClick, onPreferredToggle }: SupplierHeaderProps) => {
    return (
        <div className="sup-header">
            <div className="sup-header__main">
                <SupplierAvatar name={supplier.name} size="lg" />
                <div className="sup-header__content">
                    <div className="sup-header__title-row">
                        <h1 className="sup-header__title">{supplier.name}</h1>
                        {supplier.is_preferred && (
                            <LuStar size={18} className="sup-text-warning sup-header__star" />
                        )}
                    </div>
                    <div className="sup-header__meta">
                        <SupplierCodeCopyButton code={supplier.code} />
                        <SupplierStatusBadge status={supplier.status} />
                        <SupplierRiskBadge risk={supplier.risk_level} />
                    </div>
                </div>
            </div>
            <div className="sup-header__actions">
                <button type="button" className="sup-btn sup-btn--secondary" onClick={onPreferredToggle}>
                    <LuStar size={16} /> {supplier.is_preferred ? "Unset Preferred" : "Set Preferred"}
                </button>
                <button type="button" className="sup-btn sup-btn--secondary" onClick={onEditClick}>
                    <LuPencil size={16} /> Edit
                </button>
                <button type="button" className="sup-icon-btn" onClick={onMenuClick}>
                    <LuEllipsis size={20} />
                </button>
            </div>
        </div>
    );
};

export default SupplierHeader;