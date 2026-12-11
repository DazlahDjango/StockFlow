// frontend/src/components/sales/common/SalesTableShell.tsx

import type { ReactNode } from "react";
import { SalesSkeleton } from "./SalesSkeleton";
import { SalesEmptyState } from "./SalesEmptyState";

interface SalesTableShellProps {
    isLoading: boolean;
    isEmpty: boolean;
    emptyTitle?: string;
    emptyDescription?: string;
    emptyAction?: ReactNode;
    header?: ReactNode;
    children: ReactNode;
    footer?: ReactNode;
}

export const SalesTableShell = ({ isLoading, isEmpty, emptyTitle, emptyDescription, emptyAction, header, children, footer }: SalesTableShellProps) => {
    return (
        <div className="sls-table-shell">
            {header && <div className="sls-table-header">{header}</div>}
            <div className="sls-table-body">
                {isLoading ? (
                    <SalesSkeleton variant="table" count={5} />
                ) : isEmpty ? (
                    <SalesEmptyState title={emptyTitle} description={emptyDescription} action={emptyAction} />
                ) : (
                    children
                )}
            </div>
            {footer && <div className="sls-table-footer">{footer}</div>}
        </div>
    );
};

export default SalesTableShell;