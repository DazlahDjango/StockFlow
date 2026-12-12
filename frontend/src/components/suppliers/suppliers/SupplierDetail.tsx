// frontend/src/components/suppliers/suppliers/SupplierDetail.tsx

import type { Supplier } from "@/types/suppliers";
import SupplierHeader from "./SupplierHeader";

interface SupplierDetailProps {
    supplier: Supplier;
    children?: React.ReactNode;
    onEditClick?: () => void;
    onMenuClick?: () => void;
    onPreferredToggle?: () => void;
}

const SupplierDetail = ({ supplier, children, onEditClick, onMenuClick, onPreferredToggle }: SupplierDetailProps) => {
    return (
        <div className="sup-detail">
            <SupplierHeader
                supplier={supplier}
                onEditClick={onEditClick}
                onMenuClick={onMenuClick}
                onPreferredToggle={onPreferredToggle}
            />
            <div className="sup-detail__content">
                {children}
            </div>
        </div>
    );
};

export default SupplierDetail;