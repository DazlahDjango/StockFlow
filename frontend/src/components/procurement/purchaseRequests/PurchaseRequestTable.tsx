import { ChevronRight } from "lucide-react";
import type { PurchaseRequestListItem } from "@/types/procurement";
import { CurrencyAmount } from "@/components/procurement/common";
import PurchaseRequestStatusBadge from "./PurchaseRequestStatusBadge";
import ReferenceCell from "../common/ReferenceCell";

interface PurchaseRequestTableProps {
    items: PurchaseRequestListItem[];
    onSelect?: (id: string) => void;
    className?: string;
}

export const PurchaseRequestTable = ({ items, onSelect, className }: PurchaseRequestTableProps) => {
    return (
        <div className={`proc-table-wrap ${className ?? ""}`.trim()}>
            <table className="proc-table">
                <thead>
                    <tr>
                        <th className="proc-table__th">Reference</th>
                        <th className="proc-table__th">Title</th>
                        <th className="proc-table__th">Status</th>
                        <th className="proc-table__th proc-table__th--right">Lines</th>
                        <th className="proc-table__th proc-table__th--right">Qty</th>
                        <th className="proc-table__th proc-table__th--right">Estimated total</th>
                        <th className="proc-table__th">Updated</th>
                        <th className="proc-table__th" />
                    </tr>
                </thead>
                <tbody>
                    {items.map((item) => (
                        <tr key={item.id} className="proc-table__row" onClick={() => onSelect?.(item.id)}>
                            <td className="proc-table__td"><ReferenceCell reference={item.reference} /></td>
                            <td className="proc-table__td">{item.title}</td>
                            <td className="proc-table__td"><PurchaseRequestStatusBadge status={item.status} /></td>
                            <td className="proc-table__td proc-table__td--right">{item.line_count}</td>
                            <td className="proc-table__td proc-table__td--right">{item.total_quantity}</td>
                            <td className="proc-table__td proc-table__td--right"><CurrencyAmount amount={item.estimated_total} currency={item.currency} /></td>
                            <td className="proc-table__td">{new Date(item.updated_at).toLocaleDateString()}</td>
                            <td className="proc-table__td proc-table__td--right"><ChevronRight size={16} /></td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default PurchaseRequestTable;