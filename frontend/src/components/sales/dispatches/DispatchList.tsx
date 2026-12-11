// frontend/src/components/sales/dispatches/DispatchList.tsx

import { DispatchCard } from "./DispatchCard";
import { DispatchTable } from "./DispatchTable";
import { SalesEmptyState, SalesSkeleton } from "../common";
import type { DispatchListItem } from "@/types/sales";

interface DispatchListProps {
    items: DispatchListItem[];
    isLoading: boolean;
    viewMode: "grid" | "table";
    onView: (id: string) => void;
    onMarkInTransit: (id: string) => void;
    emptyAction?: React.ReactNode;
}

export const DispatchList = ({ items, isLoading, viewMode, onView, onMarkInTransit, emptyAction }: DispatchListProps) => {
    if (isLoading) return <SalesSkeleton variant={viewMode === "grid" ? "card" : "table"} count={6} />;
    if (items.length === 0) return <SalesEmptyState title="No dispatches" description="There are no dispatches to show." action={emptyAction} />;

    if (viewMode === "grid") {
        return (
            <div className="sls-grid sls-grid-cols-3">
                {items.map((d) => <DispatchCard key={d.id} dispatch={d} onView={onView} onMarkInTransit={onMarkInTransit} />)}
            </div>
        );
    }

    return <DispatchTable items={items} isLoading={isLoading} onView={onView} onMarkInTransit={onMarkInTransit} />;
};

export default DispatchList;