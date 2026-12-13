import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockReservation } from "@/types/inventory";
import ReservationStatusBadge from "../common/ReservationStatusBadge";
import QuantityDisplay from "../common/QuantityDisplay";

interface ReservationTableProps {
    reservations: StockReservation[];
}

export const ReservationTable: FC<ReservationTableProps> = ({ reservations }) => {
    return (
        <div className="inv-table-container">
            <table className="inv-table">
                <thead>
                    <tr>
                        <th>Product</th>
                        <th>Warehouse</th>
                        <th>Reference</th>
                        <th className="inv-text-right">Reserved</th>
                        <th>Expiry</th>
                        <th>Status</th>
                        <th className="inv-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {reservations.map((reservation) => (
                        <tr key={reservation.id} className="inv-table-row">
                            <td className="inv-font-medium">{reservation.product}</td>
                            <td className="inv-text-secondary">{reservation.warehouse}</td>
                            <td className="inv-font-mono inv-text-sm">{reservation.reference_type}:{reservation.reference_id}</td>
                            <td className="inv-text-right inv-font-medium">
                                <QuantityDisplay quantity={reservation.quantity} />
                            </td>
                            <td className="inv-text-sm inv-text-secondary">
                                {reservation.expires_at ? new Date(reservation.expires_at).toLocaleDateString() : "-"}
                            </td>
                            <td><ReservationStatusBadge status={reservation.status} /></td>
                            <td className="inv-text-right">
                                <Link to={`${reservation.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
                                    Details
                                </Link>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default ReservationTable;