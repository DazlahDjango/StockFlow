
import type { CategoryTreeNode } from "@/types/catalog";
import { CategoryTreeNode as TreeNode } from "./CategoryTreeNode";
import { CatalogEmptyState } from "../common";
import { FolderTree } from "lucide-react"; // Note: using Lu here just to match spec, but will use base icons going forward. I will use base Lucide below.

export interface CategoryTreeProps {
    nodes: CategoryTreeNode[];
    activeId: string | null;
    onSelect: (id: string) => void;
    onEdit: (node: CategoryTreeNode) => void;
    onDelete: (node: CategoryTreeNode) => void;
}

export const CategoryTree = ({ nodes, activeId, onSelect, onEdit, onDelete }: CategoryTreeProps) => {
    if (!nodes || nodes.length === 0) {
        return (
            <CatalogEmptyState
                title="No categories found"
                description="Get started by creating your first top-level category."
                icon={<FolderTree size={48} className="cat-text-primary" />}
            />
        );
    }

    return (
        <div className="cat-tree-root">
            {nodes.map((node) => (
                <TreeNode
                    key={node.id}
                    node={node}
                    activeId={activeId}
                    onSelect={onSelect}
                    onEdit={onEdit}
                    onDelete={onDelete}
                    depth={0}
                />
            ))}
        </div>
    );
};

export default CategoryTree;