// frontend/src/components/sales/common/SalesDrawer.tsx

import { X } from "lucide-react";
import type { ReactNode } from "react";

interface SalesDrawerProps {
    isOpen: boolean;
    onClose: () => void;
    title: string;
    children: ReactNode;
    footer?: ReactNode;
    size?: "sm" | "md" | "lg";
}

export const SalesDrawer = ({ isOpen, onClose, title, children, footer, size = "md" }: SalesDrawerProps) => {
    if (!isOpen) return null;

    return (
        <div className="sls-drawer-overlay" role="presentation" onClick={onClose}>
            <div className={`sls-drawer sls-drawer-${size}`} role="dialog" aria-modal="true" onClick={(e) => e.stopPropagation()}>
                <div className="sls-drawer-header">
                    <h3 className="sls-drawer-title">{title}</h3>
                    <button type="button" onClick={onClose} className="sls-icon-btn" aria-label="Close drawer">
                        <X size={20} />
                    </button>
                </div>
                <div className="sls-drawer-body">{children}</div>
                {footer && <div className="sls-drawer-footer">{footer}</div>}
            </div>
        </div>
    );
};

export default SalesDrawer;