import { type FC } from "react";
import type { StockReservation } from "@/types/inventory";
import ReservationStatusBadge from "../common/ReservationStatusBadge";
import QuantityDisplay from "../common/QuantityDisplay";

interface ReservationDetailProps {
    reservation: StockReservation;
}

export const ReservationDetail: FC<ReservationDetailProps> = ({ reservation }) => {
    return (
        <div className="inv-detail-view">
            <div className="inv-detail-header inv-flex inv-justify-between inv-items-start">
                <div>
                    <h2 className="inv-heading-2">Reservation Details</h2>
                    <div className="inv-text-muted inv-font-mono inv-mt-1">ID: {reservation.id}</div>
                </div>
                <ReservationStatusBadge status={reservation.status} />
            </div>

            <div className="inv-grid-2 inv-mt-6">
                <div className="inv-card">
                    <h4 className="inv-card-title">Reservation Info</h4>
                    <dl className="inv-dl inv-mt-4">
                        <div className="inv-dl-row">
                            <dt>Reserved Quantity</dt>
                            <dd><QuantityDisplay quantity={reservation.quantity} /></dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Reference</dt>
                            <dd className="inv-font-mono">{reservation.reference_type}:{reservation.reference_id}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Expires At</dt>
                            <dd>{reservation.expires_at ? new Date(reservation.expires_at).toLocaleString() : "Never"}</dd>
                        </div>
                    </dl>
                </div>

                <div className="inv-card">
                    <h4 className="inv-card-title">Context & Audit</h4>
                    <dl className="inv-dl inv-mt-4">
                        <div className="inv-dl-row">
                            <dt>Product ID</dt>
                            <dd className="inv-font-mono">{reservation.product}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Warehouse ID</dt>
                            <dd className="inv-font-mono">{reservation.warehouse}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Committed Movement</dt>
                            <dd className="inv-font-mono">{reservation.committed_movement || "None"}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Created At</dt>
                            <dd>{new Date(reservation.created_at).toLocaleString()}</dd>
                        </div>
                    </dl>
                </div>
            </div>
        </div>
    );
};

export default ReservationDetail;