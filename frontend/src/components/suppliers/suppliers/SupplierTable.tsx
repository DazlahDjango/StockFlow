// frontend/src/components/suppliers/suppliers/SupplierTable.tsx

import type { SupplierListItem } from "@/types/suppliers";
import { SupplierStatusBadge, SupplierRiskBadge, SupplierCodeCopyButton } from "../common";
import { LuEllipsisVertical, LuPencil, LuTrash2 } from "react-icons/lu";
import { Link } from "react-router-dom";
import { formatSupplierDate } from "@/utils/suppliers";

interface SupplierTableProps {
    suppliers: SupplierListItem[];
    onDelete?: (supplier: SupplierListItem) => void;
}

const SupplierTable = ({ suppliers, onDelete }: SupplierTableProps) => {
    return (
        <div className="sup-table-wrapper">
            <table className="sup-table">
                <thead>
                    <tr>
                        <th>Supplier</th>
                        <th>Status</th>
                        <th>Risk</th>
                        <th>Contact</th>
                        <th>Created</th>
                        <th className="sup-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {suppliers.map((supplier) => (
                        <tr key={supplier.id}>
                            <td>
                                <div className="sup-table__identity">
                                    <Link to={`/suppliers/${supplier.id}`} className="sup-table__name">
                                        {supplier.name}
                                    </Link>
                                    <SupplierCodeCopyButton code={supplier.code} />
                                </div>
                            </td>
                            <td><SupplierStatusBadge status={supplier.status} /></td>
                            <td><SupplierRiskBadge risk={supplier.risk_level} /></td>
                            <td>
                                <div className="sup-table__contact">
                                    <span>{supplier.email || "No email"}</span>
                                    <span className="sup-text-muted">{supplier.phone}</span>
                                </div>
                            </td>
                            <td className="sup-text-muted">{formatSupplierDate(supplier.created_at)}</td>
                            <td className="sup-text-right">
                                <div className="sup-table__actions">
                                    <Link to={`/suppliers/${supplier.id}/edit`} className="sup-icon-btn" title="Edit">
                                        <LuPencil size={16} />
                                    </Link>
                                    <button
                                        type="button"
                                        className="sup-icon-btn sup-text-danger"
                                        onClick={() => onDelete?.(supplier)}
                                        title="Delete"
                                    >
                                        <LuTrash2 size={16} />
                                    </button>
                                    <button type="button" className="sup-icon-btn" title="More actions">
                                        <LuEllipsisVertical size={16} />
                                    </button>
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default SupplierTable;