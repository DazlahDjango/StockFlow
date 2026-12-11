// frontend/src/components/sales/returns/ReturnList.tsx

import { ReturnCard } from "./ReturnCard";
import { ReturnTable } from "./ReturnTable";
import { SalesEmptyState, SalesSkeleton } from "../common";
import type { ReturnOrderListItem } from "@/types/sales";

interface ReturnListProps {
    items: ReturnOrderListItem[];
    isLoading: boolean;
    viewMode: "grid" | "table";
    onView: (id: string) => void;
    onApprove: (id: string) => void;
    emptyAction?: React.ReactNode;
}

export const ReturnList = ({ items, isLoading, viewMode, onView, onApprove, emptyAction }: ReturnListProps) => {
    if (isLoading) return <SalesSkeleton variant={viewMode === "grid" ? "card" : "table"} count={6} />;
    if (items.length === 0) return <SalesEmptyState title="No returns" description="There are no returns to show." action={emptyAction} />;

    if (viewMode === "grid") {
        return (
            <div className="sls-grid sls-grid-cols-3">
                {items.map((r) => <ReturnCard key={r.id} returnOrder={r} onView={onView} onApprove={onApprove} />)}
            </div>
        );
    }

    return <ReturnTable items={items} isLoading={isLoading} onView={onView} onApprove={onApprove} />;
};

export default ReturnList;