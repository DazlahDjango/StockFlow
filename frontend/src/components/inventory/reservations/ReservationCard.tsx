import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockReservation } from "@/types/inventory";
import ReservationStatusBadge from "../common/ReservationStatusBadge";
import QuantityDisplay from "../common/QuantityDisplay";
import { MapPin, Package, Calendar } from "lucide-react";

interface ReservationCardProps {
    reservation: StockReservation;
}

export const ReservationCard: FC<ReservationCardProps> = ({ reservation }) => {
    return (
        <div className="inv-card inv-reservation-card">
            <div className="inv-card-header inv-flex inv-justify-between inv-items-start">
                <div className="inv-flex inv-items-center inv-gap-2">
                    <Package className="inv-text-muted" size={18} />
                    <span className="inv-font-medium">{reservation.product}</span>
                </div>
                <ReservationStatusBadge status={reservation.status} />
            </div>
            <div className="inv-card-body inv-mt-4">
                <div className="inv-flex inv-items-center inv-gap-1 inv-text-sm inv-text-secondary inv-mb-4">
                    <MapPin size={14} />
                    <span>Warehouse: {reservation.warehouse}</span>
                </div>

                <div className="inv-grid-2 inv-gap-4 inv-text-center inv-bg-surface-elevated inv-p-4 inv-rounded-md">
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Reserved Quantity</div>
                        <QuantityDisplay quantity={reservation.quantity} />
                    </div>
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Expires At</div>
                        <div className="inv-text-sm inv-text-secondary inv-flex inv-items-center inv-justify-center inv-gap-1 inv-mt-1">
                            <Calendar size={14} />
                            {reservation.expires_at ? new Date(reservation.expires_at).toLocaleDateString() : "Never"}
                        </div>
                    </div>
                </div>
            </div>
            <div className="inv-card-footer inv-mt-4 inv-flex inv-justify-end">
                <Link to={`${reservation.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
                    View Details
                </Link>
            </div>
        </div>
    );
};

export default ReservationCard;