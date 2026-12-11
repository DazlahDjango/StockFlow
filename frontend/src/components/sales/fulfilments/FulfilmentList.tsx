// frontend/src/components/sales/fulfilments/FulfilmentList.tsx

import { FulfilmentCard } from "./FulfilmentCard";
import { FulfilmentTable } from "./FulfilmentTable";
import { SalesEmptyState, SalesSkeleton } from "../common";
import type { FulfilmentListItem } from "@/types/sales";

interface FulfilmentListProps {
    items: FulfilmentListItem[];
    isLoading: boolean;
    viewMode: "grid" | "table";
    onView: (id: string) => void;
    onStartPicking: (id: string) => void;
    onViewDetail: (id: string) => void;
    emptyAction?: React.ReactNode;
}

export const FulfilmentList = ({ items, isLoading, viewMode, onView, onStartPicking, onViewDetail, emptyAction }: FulfilmentListProps) => {
    if (isLoading) return <SalesSkeleton variant={viewMode === "grid" ? "card" : "table"} count={6} />;
    if (items.length === 0) return <SalesEmptyState title="No fulfilments" description="There are no fulfilments in progress." action={emptyAction} />;

    if (viewMode === "grid") {
        return (
            <div className="sls-grid sls-grid-cols-3">
                {items.map((f) => <FulfilmentCard key={f.id} fulfilment={f} onView={onView} onStartPicking={onStartPicking} onViewDetail={onViewDetail} />)}
            </div>
        );
    }

    return <FulfilmentTable items={items} isLoading={isLoading} onView={onView} onStartPicking={onStartPicking} />;
};

export default FulfilmentList;