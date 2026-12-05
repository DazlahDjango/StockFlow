// frontend/src/components/catalog/attributes/ProductAttributeTable.tsx

import type { ProductAttribute } from "@/types/catalog";
import { CatalogStatusBadge } from "../common";
import { Pencil, Trash2 } from "lucide-react";

export interface ProductAttributeTableProps {
    attributes: ProductAttribute[];
    onEdit: (attr: ProductAttribute) => void;
    onDelete: (attr: ProductAttribute) => void;
}

export const ProductAttributeTable = ({ attributes, onEdit, onDelete }: ProductAttributeTableProps) => {
    return (
        <div className="cat-table-wrapper">
            <table className="cat-table">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Code</th>
                        <th>Type</th>
                        <th>Scope</th>
                        <th>Status</th>
                        <th className="cat-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {attributes.map((attr) => (
                        <tr key={attr.id}>
                            <td><div className="cat-table-primary">{attr.name}</div></td>
                            <td><code className="cat-table-code">{attr.code}</code></td>
                            <td className="capitalize">{attr.value_type.replace("_", " ")}</td>
                            <td className="capitalize">{attr.scope}</td>
                            <td><CatalogStatusBadge status={attr.status} /></td>
                            <td>
                                <div className="cat-table-actions">
                                    <button className="cat-icon-btn" onClick={() => onEdit(attr)} title="Edit"><Pencil size={16} /></button>
                                    <button className="cat-icon-btn cat-text-danger" onClick={() => onDelete(attr)} title="Delete"><Trash2 size={16} /></button>
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default ProductAttributeTable;