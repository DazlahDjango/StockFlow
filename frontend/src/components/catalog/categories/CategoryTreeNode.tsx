// frontend/src/components/catalog/categories/CategoryTreeNode.tsx

import { useState } from "react";
import type { CategoryTreeNode as TreeNodeType } from "@/types/catalog";
import { ChevronRight, ChevronDown, Folder, FolderOpen, MoreVertical, Pencil, Trash2 } from "lucide-react";

export interface CategoryTreeNodeProps {
    node: TreeNodeType;
    activeId: string | null;
    onSelect: (id: string) => void;
    onEdit: (node: TreeNodeType) => void;
    onDelete: (node: TreeNodeType) => void;
    depth: number;
}

export const CategoryTreeNode = ({ node, activeId, onSelect, onEdit, onDelete, depth }: CategoryTreeNodeProps) => {
    const [isExpanded, setIsExpanded] = useState(false);
    const [showMenu, setShowMenu] = useState(false);
    const hasChildren = node.children && node.children.length > 0;
    const isActive = activeId === node.id;

    const handleToggle = (e: React.MouseEvent) => {
        e.stopPropagation();
        setIsExpanded(!isExpanded);
    };

    const handleSelect = () => {
        onSelect(node.id);
    };

    return (
        <div className="cat-tree-node-container">
            <div
                className={`cat-tree-node ${isActive ? "cat-tree-node-active" : ""}`}
                style={{ paddingLeft: `${depth * 16 + 12}px` }}
                onClick={handleSelect}
            >
                <div className="cat-tree-node-left">
                    <button
                        className={`cat-tree-toggle ${!hasChildren ? "cat-tree-toggle-hidden" : ""}`}
                        onClick={handleToggle}
                        type="button"
                    >
                        {isExpanded ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                    </button>

                    <span className="cat-tree-icon">
                        {hasChildren && isExpanded ? <FolderOpen size={16} className="cat-text-primary" /> : <Folder size={16} className="cat-text-muted" />}
                    </span>

                    <span className="cat-tree-label">{node.name}</span>
                    <span className="cat-tree-count">({node.depth})</span>
                </div>

                <div className="cat-tree-actions" onClick={(e) => e.stopPropagation()}>
                    <button className="cat-icon-btn" onClick={() => setShowMenu(!showMenu)}>
                        <MoreVertical size={16} />
                    </button>
                    {showMenu && (
                        <div className="cat-dropdown-menu">
                            <button onClick={() => { setShowMenu(false); onEdit(node); }}>
                                <Pencil size={14} /> Edit
                            </button>
                            <button onClick={() => { setShowMenu(false); onDelete(node); }} className="cat-text-danger">
                                <Trash2 size={14} /> Delete
                            </button>
                        </div>
                    )}
                </div>
            </div>

            {isExpanded && hasChildren && (
                <div className="cat-tree-children">
                    {node.children.map((child) => (
                        <CategoryTreeNode
                            key={child.id}
                            node={child}
                            activeId={activeId}
                            onSelect={onSelect}
                            onEdit={onEdit}
                            onDelete={onDelete}
                            depth={depth + 1}
                        />
                    ))}
                </div>
            )}
        </div>
    );
};

export default CategoryTreeNode;