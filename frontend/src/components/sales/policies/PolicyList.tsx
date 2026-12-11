// frontend/src/components/sales/policies/PolicyList.tsx

import { PolicyCard } from "./PolicyCard";
import { PolicyTable } from "./PolicyTable";
import { SalesEmptyState, SalesSkeleton } from "../common";
import type { SalesPolicyListItem } from "@/types/sales";

interface PolicyListProps {
    items: SalesPolicyListItem[];
    isLoading: boolean;
    viewMode: "grid" | "table";
    onView: (id: string) => void;
    onEdit: (id: string) => void;
    emptyAction?: React.ReactNode;
}

export const PolicyList = ({ items, isLoading, viewMode, onView, onEdit, emptyAction }: PolicyListProps) => {
    if (isLoading) return <SalesSkeleton variant={viewMode === "grid" ? "card" : "table"} count={6} />;
    if (items.length === 0) return <SalesEmptyState title="No policies" description="No policies are configured." action={emptyAction} />;

    if (viewMode === "grid") {
        return (
            <div className="sls-grid sls-grid-cols-3">
                {items.map((p) => <PolicyCard key={p.id} policy={p} onView={onView} onEdit={onEdit} />)}
            </div>
        );
    }

    return <PolicyTable items={items} isLoading={isLoading} onView={onView} onEdit={onEdit} />;
};

export default PolicyList;