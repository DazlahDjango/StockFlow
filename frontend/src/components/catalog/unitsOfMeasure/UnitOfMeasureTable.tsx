// frontend/src/components/catalog/unitsOfMeasure/UnitOfMeasureTable.tsx

import type { UnitOfMeasure } from "@/types/catalog";
import { CatalogStatusBadge } from "../common";
import { Pencil, Trash2 } from "lucide-react";

export interface UnitOfMeasureTableProps {
    units: UnitOfMeasure[];
    onEdit: (uom: UnitOfMeasure) => void;
    onDelete: (uom: UnitOfMeasure) => void;
}

export const UnitOfMeasureTable = ({ units, onEdit, onDelete }: UnitOfMeasureTableProps) => {
    return (
        <div className="cat-table-wrapper">
            <table className="cat-table">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Code</th>
                        <th>Type</th>
                        <th>Status</th>
                        <th className="cat-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {units.map((uom) => (
                        <tr key={uom.id}>
                            <td>
                                <div className="cat-table-primary">{uom.name}</div>
                            </td>
                            <td><code className="cat-table-code">{uom.code}</code></td>
                            <td className="capitalize">{uom.uom_type.replace("_", " ")}</td>
                            <td><CatalogStatusBadge status={uom.status} /></td>
                            <td>
                                <div className="cat-table-actions">
                                    <button className="cat-icon-btn" onClick={() => onEdit(uom)} title="Edit">
                                        <Pencil size={16} />
                                    </button>
                                    <button className="cat-icon-btn cat-text-danger" onClick={() => onDelete(uom)} title="Delete">
                                        <Trash2 size={16} />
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

export default UnitOfMeasureTable;