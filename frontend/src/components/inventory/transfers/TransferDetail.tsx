import { type FC } from "react";
import type { StockTransfer } from "@/types/inventory";
import TransferStatusBadge from "../common/TransferStatusBadge";
import QuantityDisplay from "../common/QuantityDisplay";
import { ArrowRight } from "lucide-react";

interface TransferDetailProps {
    transfer: StockTransfer;
}

export const TransferDetail: FC<TransferDetailProps> = ({ transfer }) => {
    return (
        <div className="inv-detail-view">
            <div className="inv-detail-header inv-flex inv-justify-between inv-items-start">
                <div>
                    <h2 className="inv-heading-2">Stock Transfer</h2>
                    <div className="inv-text-muted inv-font-mono inv-mt-1">ID: {transfer.id}</div>
                </div>
                <TransferStatusBadge status={transfer.status} />
            </div>

            <div className="inv-card inv-mt-6">
                <div className="inv-flex inv-items-center inv-justify-center inv-gap-8 inv-py-4 inv-bg-surface-elevated inv-rounded-md">
                    <div className="inv-text-center">
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Source Warehouse</div>
                        <div className="inv-font-medium inv-font-mono">{transfer.source_warehouse}</div>
                    </div>
                    <ArrowRight className="inv-text-muted" size={24} />
                    <div className="inv-text-center">
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Destination Warehouse</div>
                        <div className="inv-font-medium inv-font-mono">{transfer.destination_warehouse}</div>
                    </div>
                </div>
            </div>

            <div className="inv-card inv-mt-4">
                <h4 className="inv-card-title">Transfer Lines</h4>
                <div className="inv-table-container inv-mt-4">
                    <table className="inv-table">
                        <thead>
                            <tr>
                                <th>Product ID</th>
                                <th className="inv-text-right">Quantity</th>
                            </tr>
                        </thead>
                        <tbody>
                            {transfer.lines.map((line) => (
                                <tr key={line.id}>
                                    <td className="inv-font-mono">{line.product}</td>
                                    <td className="inv-text-right"><QuantityDisplay quantity={line.quantity} /></td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            <div className="inv-grid-2 inv-mt-4">
                <div className="inv-card">
                    <h4 className="inv-card-title">Metadata</h4>
                    <dl className="inv-dl inv-mt-4">
                        <div className="inv-dl-row">
                            <dt>Note</dt>
                            <dd>{transfer.note || "None"}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Created At</dt>
                            <dd>{new Date(transfer.created_at).toLocaleString()}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Completed At</dt>
                            <dd>{transfer.completed_at ? new Date(transfer.completed_at).toLocaleString() : "Pending"}</dd>
                        </div>
                    </dl>
                </div>
            </div>
        </div>
    );
};

export default TransferDetail;