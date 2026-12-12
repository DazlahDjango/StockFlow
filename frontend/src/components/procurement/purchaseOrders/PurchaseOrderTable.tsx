import { ChevronRight } from "lucide-react";
import type { PurchaseOrderListItem } from "@/types/procurement";
import { CurrencyAmount, OutstandingQuantityBadge, ReferenceCell } from "@/components/procurement/common";
import PurchaseOrderStatusBadge from "./PurchaseOrderStatusBadge";

interface PurchaseOrderTableProps {
    items: PurchaseOrderListItem[];
    onSelect?: (id: string) => void;
    className?: string;
}

export const PurchaseOrderTable = ({ items, onSelect, className }: PurchaseOrderTableProps) => {
    return (
        <div className={`proc-table-wrap ${className ?? ""}`.trim()}>
            <table className="proc-table">
                <thead>
                    <tr>
                        <th className="proc-table__th">Reference</th>
                        <th className="proc-table__th">Supplier</th>
                        <th className="proc-table__th">Status</th>
                        <th className="proc-table__th">Priority</th>
                        <th className="proc-table__th proc-table__th--right">Lines</th>
                        <th className="proc-table__th proc-table__th--right">Received</th>
                        <th className="proc-table__th proc-table__th--right">Total</th>
                        <th className="proc-table__th">Delivery</th>
                        <th className="proc-table__th" />
                    </tr>
                </thead>
                <tbody>
                    {items.map((item) => (
                        <tr key={item.id} className="proc-table__row" onClick={() => onSelect?.(item.id)}>
                            <td className="proc-table__td"><ReferenceCell reference={item.reference} /></td>
                            <td className="proc-table__td">{item.supplier}</td>
                            <td className="proc-table__td"><PurchaseOrderStatusBadge status={item.status} /></td>
                            <td className="proc-table__td">{item.priority}</td>
                            <td className="proc-table__td proc-table__td--right">{item.line_count}</td>
                            <td className="proc-table__td proc-table__td--right"><OutstandingQuantityBadge quantity={item.received_quantity} /></td>
                            <td className="proc-table__td proc-table__td--right"><CurrencyAmount amount={item.order_total} currency={item.currency} /></td>
                            <td className="proc-table__td">{item.expected_delivery_date ?? "—"}</td>
                            <td className="proc-table__td proc-table__td--right"><ChevronRight size={16} /></td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default PurchaseOrderTable;