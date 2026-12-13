import { type FC } from "react";
import type { StockCount } from "@/types/inventory";
import CountStatusBadge from "../common/CountStatusBadge";
import QuantityDisplay from "../common/QuantityDisplay";

interface CountDetailProps {
    count: StockCount;
}

export const CountDetail: FC<CountDetailProps> = ({ count }) => {
    return (
        <div className="inv-detail-view">
            <div className="inv-detail-header inv-flex inv-justify-between inv-items-start">
                <div>
                    <h2 className="inv-heading-2">Stock Count Session</h2>
                    <div className="inv-text-muted inv-font-mono inv-mt-1">ID: {count.id}</div>
                </div>
                <CountStatusBadge status={count.status} />
            </div>

            <div className="inv-card inv-mt-6">
                <div className="inv-flex inv-items-center inv-justify-between inv-py-2">
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Warehouse ID</div>
                        <div className="inv-font-medium inv-font-mono">{count.warehouse}</div>
                    </div>
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Opened At</div>
                        <div className="inv-font-medium">{new Date(count.opened_at).toLocaleString()}</div>
                    </div>
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Posted At</div>
                        <div className="inv-font-medium">{count.posted_at ? new Date(count.posted_at).toLocaleString() : "Pending"}</div>
                    </div>
                </div>
            </div>

            <div className="inv-card inv-mt-4">
                <h4 className="inv-card-title">Count Lines & Variance</h4>
                <div className="inv-table-container inv-mt-4">
                    <table className="inv-table">
                        <thead>
                            <tr>
                                <th>Product ID</th>
                                <th className="inv-text-right">Book Qty</th>
                                <th className="inv-text-right">Counted Qty</th>
                                <th className="inv-text-right">Variance</th>
                                <th>Applied Movement</th>
                            </tr>
                        </thead>
                        <tbody>
                            {count.lines.map((line) => (
                                <tr key={line.id}>
                                    <td className="inv-font-mono">{line.product}</td>
                                    <td className="inv-text-right"><QuantityDisplay quantity={line.book_quantity} /></td>
                                    <td className="inv-text-right"><QuantityDisplay quantity={line.counted_quantity} /></td>
                                    <td className="inv-text-right">
                                        <span className={
                                            Number(line.variance) > 0 ? "inv-text-success" :
                                                Number(line.variance) < 0 ? "inv-text-danger" : "inv-text-muted"
                                        }>
                                            {Number(line.variance) > 0 ? "+" : ""}{line.variance}
                                        </span>
                                    </td>
                                    <td className="inv-font-mono inv-text-sm">{line.applied_movement || "Pending"}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            {count.note && (
                <div className="inv-card inv-mt-4">
                    <h4 className="inv-card-title">Note</h4>
                    <p className="inv-text-secondary inv-mt-2">{count.note}</p>
                </div>
            )}
        </div>
    );
};

export default CountDetail;