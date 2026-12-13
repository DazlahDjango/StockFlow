import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockMovement } from "@/types/inventory";
import MovementDirectionBadge from "../common/MovementDirectionBadge";
import MovementTypeBadge from "../common/MovementTypeBadge";
import QuantityDisplay from "../common/QuantityDisplay";

interface MovementTableProps {
    movements: StockMovement[];
}

export const MovementTable: FC<MovementTableProps> = ({ movements }) => {
    return (
        <div className="inv-table-container">
            <table className="inv-table">
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Type</th>
                        <th>Direction</th>
                        <th>Reference</th>
                        <th>Product / Warehouse</th>
                        <th className="inv-text-right">Quantity</th>
                        <th className="inv-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {movements.map((movement) => (
                        <tr key={movement.id} className="inv-table-row">
                            <td className="inv-text-secondary inv-text-sm">
                                {new Date(movement.occurred_at).toLocaleString()}
                            </td>
                            <td><MovementTypeBadge type={movement.movement_type} /></td>
                            <td><MovementDirectionBadge direction={movement.direction} /></td>
                            <td className="inv-font-mono inv-text-sm">
                                {movement.reference_type}:{movement.reference_id}
                            </td>
                            <td>
                                <div className="inv-font-medium">{movement.product}</div>
                                <div className="inv-text-xs inv-text-muted">WH: {movement.warehouse}</div>
                            </td>
                            <td className="inv-text-right inv-font-medium">
                                <QuantityDisplay quantity={movement.quantity} direction={movement.direction} />
                            </td>
                            <td className="inv-text-right">
                                <Link to={`${movement.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
                                    View
                                </Link>
                            </td>
                        </tr>
                    ))}
                    {movements.length === 0 && (
                        <tr>
                            <td colSpan={7} className="inv-text-center inv-text-muted inv-py-8">
                                No movements found.
                            </td>
                        </tr>
                    )}
                </tbody>
            </table>
        </div>
    );
};

export default MovementTable;