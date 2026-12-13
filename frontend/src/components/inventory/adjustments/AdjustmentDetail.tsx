import { type FC } from "react";
import type { StockAdjustment } from "@/types/inventory";
import AdjustmentStatusBadge from "../common/AdjustmentStatusBadge";
import QuantityDisplay from "../common/QuantityDisplay";

interface AdjustmentDetailProps {
    adjustment: StockAdjustment;
}

export const AdjustmentDetail: FC<AdjustmentDetailProps> = ({ adjustment }) => {
    return (
        <div className="inv-detail-view">
            <div className="inv-detail-header inv-flex inv-justify-between inv-items-start">
                <div>
                    <h2 className="inv-heading-2">Stock Adjustment</h2>
                    <div className="inv-text-muted inv-font-mono inv-mt-1">ID: {adjustment.id}</div>
                </div>
                <AdjustmentStatusBadge status={adjustment.status} />
            </div>

            <div className="inv-card inv-mt-6">
                <div className="inv-flex inv-items-center inv-justify-between inv-py-2">
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Warehouse ID</div>
                        <div className="inv-font-medium inv-font-mono">{adjustment.warehouse}</div>
                    </div>
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Reason ID</div>
                        <div className="inv-font-medium inv-font-mono">{adjustment.reason}</div>
                    </div>
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Posted At</div>
                        <div className="inv-font-medium">{adjustment.posted_at ? new Date(adjustment.posted_at).toLocaleString() : "Pending"}</div>
                    </div>
                </div>
            </div>

            <div className="inv-card inv-mt-4">
                <h4 className="inv-card-title">Adjustment Lines</h4>
                <div className="inv-table-container inv-mt-4">
                    <table className="inv-table">
                        <thead>
                            <tr>
                                <th>Product ID</th>
                                <th className="inv-text-right">Adjustment Qty</th>
                                <th className="inv-text-right">Book Qty</th>
                                <th>Applied Movement</th>
                            </tr>
                        </thead>
                        <tbody>
                            {adjustment.lines.map((line) => (
                                <tr key={line.id}>
                                    <td className="inv-font-mono">{line.product}</td>
                                    <td className="inv-text-right"><QuantityDisplay quantity={line.quantity} /></td>
                                    <td className="inv-text-right"><QuantityDisplay quantity={line.book_quantity} /></td>
                                    <td className="inv-font-mono inv-text-sm">{line.applied_movement || "Pending"}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            {adjustment.note && (
                <div className="inv-card inv-mt-4">
                    <h4 className="inv-card-title">Note</h4>
                    <p className="inv-text-secondary inv-mt-2">{adjustment.note}</p>
                </div>
            )}
        </div>
    );
};

export default AdjustmentDetail;