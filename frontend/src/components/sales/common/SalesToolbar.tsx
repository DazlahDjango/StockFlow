// frontend/src/components/sales/common/SalesToolbar.tsx

import type { ReactNode } from "react";

interface SalesToolbarProps {
    left?: ReactNode;
    right?: ReactNode;
    children?: ReactNode;
}

export const SalesToolbar = ({ left, right, children }: SalesToolbarProps) => {
    return (
        <div className="sls-toolbar">
            {left && <div className="sls-toolbar-left">{left}</div>}
            {children && <div className="sls-toolbar-center">{children}</div>}
            {right && <div className="sls-toolbar-right">{right}</div>}
        </div>
    );
};

export default SalesToolbar;