// frontend/src/components/sales/reservations/ReservationDetail.tsx

import { SalesPageHeader, SalesStatusTag, QuantityText } from "../common";
import { describeReservationStatus } from "@/utils/sales";
import type { Reservation } from "@/types/sales";

interface ReservationDetailProps {
    reservation: Reservation;
    onBack: () => void;
    onRelease: () => void;
}

export const ReservationDetail = ({ reservation, onBack, onRelease }: ReservationDetailProps) => {
    return (
        <div className="sls-reservation-detail">
            <SalesPageHeader
                title={reservation.reference || `Reservation ${reservation.id.slice(0, 8)}`}
                description={`Product: ${reservation.product_id}`}
                breadcrumbs={<button onClick={onBack} className="sls-btn-text">← Back to Reservations</button>}
                actions={["active", "partially_consumed"].includes(reservation.status) ? (
                    <button onClick={onRelease} className="sls-btn sls-btn-danger">Release Reservation</button>
                ) : null}
            />

            <div className="sls-card sls-mt-6">
                <h3 className="sls-card-title">Reservation Details</h3>
                <div className="sls-detail-list">
                    <div className="sls-detail-row">
                        <span className="sls-detail-label">Status</span>
                        <SalesStatusTag descriptor={describeReservationStatus(reservation.status)} />
                    </div>
                    <div className="sls-detail-row">
                        <span className="sls-detail-label">Order ID</span>
                        <span>{reservation.order_id}</span>
                    </div>
                    <div className="sls-detail-row">
                        <span className="sls-detail-label">Line ID</span>
                        <span>{reservation.line_id}</span>
                    </div>
                    <div className="sls-detail-row">
                        <span className="sls-detail-label">Quantity Reserved</span>
                        <QuantityText value={reservation.quantity_reserved} className="sls-font-bold" />
                    </div>
                    <div className="sls-detail-row">
                        <span className="sls-detail-label">Quantity Consumed</span>
                        <QuantityText value={reservation.quantity_consumed} variant="muted" />
                    </div>
                    <div className="sls-detail-row">
                        <span className="sls-detail-label">Expires At</span>
                        <span>{reservation.expires_at ? new Date(reservation.expires_at).toLocaleString() : "Never"}</span>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ReservationDetail;