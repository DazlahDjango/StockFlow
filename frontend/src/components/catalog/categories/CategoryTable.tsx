// frontend/src/components/catalog/categories/CategoryTable.tsx

import type { Category } from "@/types/catalog";
import { CatalogStatusBadge } from "../common";
import { Pencil, Trash2, Eye } from "lucide-react";

export interface CategoryTableProps {
    categories: Category[];
    onEdit: (category: Category) => void;
    onDelete: (category: Category) => void;
    onView: (category: Category) => void;
}

export const CategoryTable = ({ categories, onEdit, onDelete, onView }: CategoryTableProps) => {
    return (
        <div className="cat-table-wrapper">
            <table className="cat-table">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Slug</th>
                        <th>Status</th>
                        <th>Depth</th>
                        <th className="cat-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {categories.map((category) => (
                        <tr key={category.id}>
                            <td>
                                <div className="cat-table-primary">{category.name}</div>
                            </td>
                            <td><code className="cat-table-code">{category.slug}</code></td>
                            <td><CatalogStatusBadge status={category.status} /></td>
                            <td>{category.depth}</td>
                            <td>
                                <div className="cat-table-actions">
                                    <button className="cat-icon-btn" onClick={() => onView(category)} title="View"><Eye size={16} /></button>
                                    <button className="cat-icon-btn" onClick={() => onEdit(category)} title="Edit"><Pencil size={16} /></button>
                                    <button className="cat-icon-btn cat-text-danger" onClick={() => onDelete(category)} title="Delete"><Trash2 size={16} /></button>
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default CategoryTable;