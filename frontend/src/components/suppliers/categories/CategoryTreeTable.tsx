// frontend/src/components/suppliers/categories/CategoryTreeTable.tsx

import type { SupplierCategoryTreeNode } from "@/types/suppliers";
import { flattenCategoryTree } from "@/utils/suppliers";
import { LuFolder, LuPencil, LuTrash2, LuMoveRight } from "react-icons/lu";

interface CategoryTreeTableProps {
    tree: SupplierCategoryTreeNode[];
    onEdit?: (category: SupplierCategoryTreeNode["category"]) => void;
    onDelete?: (category: SupplierCategoryTreeNode["category"]) => void;
    onMove?: (category: SupplierCategoryTreeNode["category"]) => void;
}

const CategoryTreeTable = ({ tree, onEdit, onDelete, onMove }: CategoryTreeTableProps) => {
    const flat = flattenCategoryTree(tree);

    return (
        <div className="sup-table-wrapper">
            <table className="sup-table">
                <thead>
                    <tr>
                        <th>Category Name</th>
                        <th>Slug</th>
                        <th>Status</th>
                        <th className="sup-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {flat.map(({ category, depth }) => (
                        <tr key={category.id}>
                            <td>
                                <div className="sup-flex-align-center sup-gap-2" style={{ paddingLeft: `${depth * 24}px` }}>
                                    <LuFolder size={16} className={depth === 0 ? "sup-text-primary" : "sup-text-muted"} />
                                    <span className="sup-table__name">{category.name}</span>
                                </div>
                            </td>
                            <td className="sup-text-muted">{category.slug}</td>
                            <td>
                                <span className={`sup-badge ${category.is_active ? "sup-badge--success" : "sup-badge--danger"}`}>
                                    {category.is_active ? "Active" : "Inactive"}
                                </span>
                            </td>
                            <td className="sup-text-right">
                                <div className="sup-table__actions">
                                    {onMove && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onMove(category)} title="Move">
                                            <LuMoveRight size={16} />
                                        </button>
                                    )}
                                    {onEdit && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onEdit(category)} title="Edit">
                                            <LuPencil size={16} />
                                        </button>
                                    )}
                                    {onDelete && (
                                        <button type="button" className="sup-icon-btn sup-text-danger" onClick={() => onDelete(category)} title="Delete">
                                            <LuTrash2 size={16} />
                                        </button>
                                    )}
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default CategoryTreeTable;