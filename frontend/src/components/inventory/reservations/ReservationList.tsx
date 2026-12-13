import { type FC } from "react";
import type { StockReservation } from "@/types/inventory";
import ReservationCard from "./ReservationCard";
import ReservationTable from "./ReservationTable";
import InventoryEmptyState from "../common/InventoryEmptyState";

interface ReservationListProps {
    reservations: StockReservation[];
    viewMode: "table" | "card";
    loading: boolean;
}

export const ReservationList: FC<ReservationListProps> = ({ reservations, viewMode, loading }) => {
    if (loading) {
        return <div className="inv-loading-state">Loading reservations...</div>;
    }

    if (reservations.length === 0) {
        return <InventoryEmptyState title="No reservations found" description="There are no stock reservations matching your criteria." />;
    }

    if (viewMode === "table") {
        return <ReservationTable reservations={reservations} />;
    }

    return (
        <div className="inv-grid-cards">
            {reservations.map((reservation) => (
                <ReservationCard key={reservation.id} reservation={reservation} />
            ))}
        </div>
    );
};

export default ReservationList;