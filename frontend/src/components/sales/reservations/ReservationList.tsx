// frontend/src/components/sales/reservations/ReservationList.tsx

import { ReservationCard } from "./ReservationCard";
import { ReservationTable } from "./ReservationTable";
import { SalesEmptyState, SalesSkeleton } from "../common";
import type { ReservationListItem } from "@/types/sales";

interface ReservationListProps {
    items: ReservationListItem[];
    isLoading: boolean;
    viewMode: "grid" | "table";
    onView: (id: string) => void;
    onRelease: (id: string) => void;
    emptyAction?: React.ReactNode;
}

export const ReservationList = ({ items, isLoading, viewMode, onView, onRelease, emptyAction }: ReservationListProps) => {
    if (isLoading) return <SalesSkeleton variant={viewMode === "grid" ? "card" : "table"} count={6} />;
    if (items.length === 0) return <SalesEmptyState title="No reservations" description="There are no active or historic reservations." action={emptyAction} />;

    if (viewMode === "grid") {
        return (
            <div className="sls-grid sls-grid-cols-3">
                {items.map((res) => <ReservationCard key={res.id} reservation={res} onView={onView} onRelease={onRelease} />)}
            </div>
        );
    }

    return <ReservationTable items={items} isLoading={isLoading} onView={onView} onRelease={onRelease} />;
};

export default ReservationList;