import { ChevronRight } from "lucide-react";
import type { SupplierOrderReference } from "@/types/procurement";
import { ReferenceCell, SupplierReferenceBadge } from "@/components/procurement/common";

interface SupplierReferenceTableProps {
    items: SupplierOrderReference[];
    onSelect?: (id: string) => void;
    className?: string;
}

export const SupplierReferenceTable = ({ items, onSelect, className }: SupplierReferenceTableProps) => {
    return (
        <div className={`proc-table-wrap ${className ?? ""}`.trim()}>
            <table className="proc-table">
                <thead>
                    <tr>
                        <th className="proc-table__th">Reference</th>
                        <th className="proc-table__th">Purchase order</th>
                        <th className="proc-table__th">Supplier</th>
                        <th className="proc-table__th">Status</th>
                        <th className="proc-table__th">Created</th>
                        <th className="proc-table__th" />
                    </tr>
                </thead>
                <tbody>
                    {items.map((item) => (
                        <tr key={item.id} className="proc-table__row" onClick={() => onSelect?.(item.id)}>
                            <td className="proc-table__td"><ReferenceCell reference={item.reference} /></td>
                            <td className="proc-table__td"><ReferenceCell reference={item.purchase_order} /></td>
                            <td className="proc-table__td">{item.supplier}</td>
                            <td className="proc-table__td"><SupplierReferenceBadge status={item.status} reference={item.reference} /></td>
                            <td className="proc-table__td">{new Date(item.created_at).toLocaleDateString()}</td>
                            <td className="proc-table__td proc-table__td--right"><ChevronRight size={16} /></td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default SupplierReferenceTable;