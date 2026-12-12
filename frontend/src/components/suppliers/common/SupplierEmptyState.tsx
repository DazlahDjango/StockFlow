// frontend/src/components/suppliers/common/SupplierEmptyState.tsx

import type { ReactNode } from "react";
import { LuTruck } from "react-icons/lu";

interface SupplierEmptyStateProps {
    title: string;
    description: string;
    icon?: ReactNode;
    action?: ReactNode;
}

const SupplierEmptyState = ({ title, description, icon, action }: SupplierEmptyStateProps) => {
    return (
        <div className="sup-empty">
            <div className="sup-empty__icon">
                {icon || <LuTruck size={32} />}
            </div>
            <h3 className="sup-empty__title">{title}</h3>
            <p className="sup-empty__desc">{description}</p>
            {action && <div className="sup-empty__action">{action}</div>}
        </div>
    );
};

export default SupplierEmptyState;