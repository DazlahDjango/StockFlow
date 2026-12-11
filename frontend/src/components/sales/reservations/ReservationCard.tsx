// frontend/src/components/sales/reservations/ReservationCard.tsx

import { Package, Clock, Calendar, Eye, XCircle } from "lucide-react";
import { SalesStatusTag, QuantityText, SalesScopeGuard } from "../common";
import { describeReservationStatus } from "@/utils/sales";
import type { ReservationListItem } from "@/types/sales";

interface ReservationCardProps {
    reservation: ReservationListItem;
    onView: (id: string) => void;
    onRelease: (id: string) => void;
}

export const ReservationCard = ({ reservation, onView, onRelease }: ReservationCardProps) => {
    const descriptor = describeReservationStatus(reservation.status);

    return (
        <div className="sls-card sls-reservation-card" onClick={() => onView(reservation.id)}>
            <div className="sls-card-header">
                <div className="sls-card-title-group">
                    <h3 className="sls-card-title">{reservation.reference || reservation.id.slice(0, 8)}</h3>
                    <span className="sls-card-subtitle">Line: {reservation.line_id.slice(0, 8)}</span>
                </div>
                <SalesStatusTag descriptor={descriptor} size="sm" />
            </div>

            <div className="sls-card-body">
                <div className="sls-card-row">
                    <Package size={14} className="sls-icon-muted" />
                    <span>Product: {reservation.product_id || "N/A"}</span>
                </div>
                <div className="sls-card-row">
                    <Clock size={14} className="sls-icon-muted" />
                    <span>Qty: <QuantityText value={reservation.quantity_reserved} /></span>
                </div>
                {reservation.expires_at && (
                    <div className="sls-card-row">
                        <Calendar size={14} className="sls-icon-muted" />
                        <span>Expires: {new Date(reservation.expires_at).toLocaleString()}</span>
                    </div>
                )}
            </div>

            <div className="sls-card-actions" onClick={(e) => e.stopPropagation()}>
                <button className="sls-icon-btn" onClick={() => onView(reservation.id)} title="View"><Eye size={16} /></button>
                <SalesScopeGuard permissions={["sales.reservation.release"]}>
                    {["active", "partially_consumed"].includes(reservation.status) && (
                        <button className="sls-icon-btn sls-text-danger" onClick={() => onRelease(reservation.id)} title="Release"><XCircle size={16} /></button>
                    )}
                </SalesScopeGuard>
            </div>
        </div>
    );
};

export default ReservationCard;