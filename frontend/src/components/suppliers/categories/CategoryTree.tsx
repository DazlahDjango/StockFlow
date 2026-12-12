// frontend/src/components/suppliers/categories/CategoryTree.tsx

import { useState } from "react";
import type { SupplierCategoryTreeNode } from "@/types/suppliers";
import { LuChevronRight, LuChevronDown, LuFolder, LuFolderOpen, LuPencil, LuTrash2, LuMoveRight } from "react-icons/lu";

interface CategoryTreeProps {
    nodes: SupplierCategoryTreeNode[];
    onEdit?: (category: SupplierCategoryTreeNode["category"]) => void;
    onDelete?: (category: SupplierCategoryTreeNode["category"]) => void;
    onMove?: (category: SupplierCategoryTreeNode["category"]) => void;
}

interface CategoryTreeNodeProps {
    node: SupplierCategoryTreeNode;
    level: number;
    onEdit?: (category: SupplierCategoryTreeNode["category"]) => void;
    onDelete?: (category: SupplierCategoryTreeNode["category"]) => void;
    onMove?: (category: SupplierCategoryTreeNode["category"]) => void;
}

const CategoryTreeNode = ({ node, level, onEdit, onDelete, onMove }: CategoryTreeNodeProps) => {
    const [isOpen, setIsOpen] = useState(true);
    const hasChildren = node.children && node.children.length > 0;

    return (
        <div className="sup-tree-node">
            <div className="sup-tree-node__row" style={{ paddingLeft: `${level * 20 + 12}px` }}>
                <div className="sup-tree-node__toggle" onClick={() => setIsOpen(!isOpen)}>
                    {hasChildren ? (
                        isOpen ? <LuChevronDown size={16} className="sup-text-muted" /> : <LuChevronRight size={16} className="sup-text-muted" />
                    ) : (
                        <span className="sup-tree-node__spacer" />
                    )}
                </div>

                <div className="sup-tree-node__content">
                    {hasChildren && isOpen ? (
                        <LuFolderOpen size={16} className="sup-text-primary" />
                    ) : (
                        <LuFolder size={16} className="sup-text-muted" />
                    )}
                    <span className="sup-tree-node__label">{node.category.name}</span>
                </div>

                <div className="sup-tree-node__actions">
                    {onMove && (
                        <button type="button" className="sup-icon-btn" onClick={() => onMove(node.category)} title="Move">
                            <LuMoveRight size={14} />
                        </button>
                    )}
                    {onEdit && (
                        <button type="button" className="sup-icon-btn" onClick={() => onEdit(node.category)} title="Edit">
                            <LuPencil size={14} />
                        </button>
                    )}
                    {onDelete && (
                        <button type="button" className="sup-icon-btn sup-text-danger" onClick={() => onDelete(node.category)} title="Delete">
                            <LuTrash2 size={14} />
                        </button>
                    )}
                </div>
            </div>

            {hasChildren && isOpen && (
                <div className="sup-tree-node__children">
                    {node.children.map((child) => (
                        <CategoryTreeNode
                            key={child.category.id}
                            node={child}
                            level={level + 1}
                            onEdit={onEdit}
                            onDelete={onDelete}
                            onMove={onMove}
                        />
                    ))}
                </div>
            )}
        </div>
    );
};

const CategoryTree = ({ nodes, onEdit, onDelete, onMove }: CategoryTreeProps) => {
    if (nodes.length === 0) return null;

    return (
        <div className="sup-tree">
            {nodes.map((node) => (
                <CategoryTreeNode
                    key={node.category.id}
                    node={node}
                    level={0}
                    onEdit={onEdit}
                    onDelete={onDelete}
                    onMove={onMove}
                />
            ))}
        </div>
    );
};

export default CategoryTree;