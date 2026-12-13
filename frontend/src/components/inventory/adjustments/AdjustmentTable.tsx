import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockAdjustment } from "@/types/inventory";
import AdjustmentStatusBadge from "../common/AdjustmentStatusBadge";

interface AdjustmentTableProps {
    adjustments: StockAdjustment[];
}

export const AdjustmentTable: FC<AdjustmentTableProps> = ({ adjustments }) => {
    return (
        <div className="inv-table-container">
            <table className="inv-table">
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Warehouse</th>
                        <th>Reason</th>
                        <th className="inv-text-right">Lines</th>
                        <th>Status</th>
                        <th className="inv-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {adjustments.map((adjustment) => (
                        <tr key={adjustment.id} className="inv-table-row">
                            <td className="inv-text-sm inv-text-secondary">
                                {new Date(adjustment.created_at).toLocaleDateString()}
                            </td>
                            <td className="inv-font-mono inv-text-sm">{adjustment.warehouse}</td>
                            <td className="inv-font-mono inv-text-sm">{adjustment.reason}</td>
                            <td className="inv-text-right inv-font-medium">{adjustment.lines.length}</td>
                            <td><AdjustmentStatusBadge status={adjustment.status} /></td>
                            <td className="inv-text-right">
                                <Link to={`${adjustment.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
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

export default AdjustmentTable;