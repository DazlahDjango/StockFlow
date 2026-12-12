import { ChevronRight } from "lucide-react";
import type { GoodsReceiptListItem } from "@/types/procurement";
import { ReferenceCell } from "@/components/procurement/common";
import GoodsReceiptStatusBadge from "./GoodsReceiptStatusBadge";

interface GoodsReceiptTableProps {
    items: GoodsReceiptListItem[];
    onSelect?: (id: string) => void;
    className?: string;
}

export const GoodsReceiptTable = ({ items, onSelect, className }: GoodsReceiptTableProps) => {
    return (
        <div className={`proc-table-wrap ${className ?? ""}`.trim()}>
            <table className="proc-table">
                <thead>
                    <tr>
                        <th className="proc-table__th">Reference</th>
                        <th className="proc-table__th">PO</th>
                        <th className="proc-table__th">Supplier</th>
                        <th className="proc-table__th">Status</th>
                        <th className="proc-table__th proc-table__th--right">Lines</th>
                        <th className="proc-table__th proc-table__th--right">Qty</th>
                        <th className="proc-table__th">Received</th>
                        <th className="proc-table__th" />
                    </tr>
                </thead>
                <tbody>
                    {items.map((item) => (
                        <tr key={item.id} className="proc-table__row" onClick={() => onSelect?.(item.id)}>
                            <td className="proc-table__td"><ReferenceCell reference={item.reference} /></td>
                            <td className="proc-table__td"><ReferenceCell reference={item.purchase_order} /></td>
                            <td className="proc-table__td">{item.supplier}</td>
                            <td className="proc-table__td"><GoodsReceiptStatusBadge status={item.status} /></td>
                            <td className="proc-table__td proc-table__td--right">{item.line_count}</td>
                            <td className="proc-table__td proc-table__td--right">{item.total_quantity}</td>
                            <td className="proc-table__td">{item.received_at ? new Date(item.received_at).toLocaleDateString() : "—"}</td>
                            <td className="proc-table__td proc-table__td--right"><ChevronRight size={16} /></td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default GoodsReceiptTable;