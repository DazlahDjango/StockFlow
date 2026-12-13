import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockTransfer } from "@/types/inventory";
import TransferStatusBadge from "../common/TransferStatusBadge";
import { ArrowRight } from "lucide-react";

interface TransferTableProps {
    transfers: StockTransfer[];
}

export const TransferTable: FC<TransferTableProps> = ({ transfers }) => {
    return (
        <div className="inv-table-container">
            <table className="inv-table">
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Route</th>
                        <th className="inv-text-right">Lines</th>
                        <th>Status</th>
                        <th className="inv-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {transfers.map((transfer) => (
                        <tr key={transfer.id} className="inv-table-row">
                            <td className="inv-text-sm inv-text-secondary">
                                {new Date(transfer.created_at).toLocaleDateString()}
                            </td>
                            <td>
                                <div className="inv-flex inv-items-center inv-gap-2 inv-font-mono inv-text-sm">
                                    <span>{transfer.source_warehouse}</span>
                                    <ArrowRight size={12} className="inv-text-muted" />
                                    <span>{transfer.destination_warehouse}</span>
                                </div>
                            </td>
                            <td className="inv-text-right inv-font-medium">{transfer.lines.length}</td>
                            <td><TransferStatusBadge status={transfer.status} /></td>
                            <td className="inv-text-right">
                                <Link to={`${transfer.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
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

export default TransferTable;