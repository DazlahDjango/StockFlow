// frontend/src/components/catalog/categories/CategoryCard.tsx

import type { Category } from "@/types/catalog";
import { CatalogStatusBadge } from "../common";
import { Folder, MoreHorizontal, Pencil, Trash2, ArrowRight } from "lucide-react";
import { useState } from "react";

export interface CategoryCardProps {
    category: Category;
    onEdit: (category: Category) => void;
    onDelete: (category: Category) => void;
    onView: (category: Category) => void;
}

export const CategoryCard = ({ category, onEdit, onDelete, onView }: CategoryCardProps) => {
    const [showMenu, setShowMenu] = useState(false);

    return (
        <div className="cat-card">
            <div className="cat-card-header">
                <div className="cat-card-icon-wrapper">
                    <Folder size={20} className="cat-text-primary" />
                </div>
                <div className="cat-card-title-group">
                    <h3 className="cat-card-title">{category.name}</h3>
                    <span className="cat-card-slug">{category.slug}</span>
                </div>
                <div className="cat-card-menu-container">
                    <button className="cat-icon-btn" onClick={() => setShowMenu(!showMenu)}>
                        <MoreHorizontal size={18} />
                    </button>
                    {showMenu && (
                        <div className="cat-dropdown-menu cat-dropdown-right">
                            <button onClick={() => { setShowMenu(false); onEdit(category); }}><Pencil size={14} /> Edit</button>
                            <button onClick={() => { setShowMenu(false); onDelete(category); }} className="cat-text-danger"><Trash2 size={14} /> Delete</button>
                        </div>
                    )}
                </div>
            </div>

            <div className="cat-card-body">
                <CatalogStatusBadge status={category.status} />
                <span className="cat-card-depth">Depth: {category.depth}</span>
            </div>

            <div className="cat-card-footer">
                <button className="cat-btn-text" onClick={() => onView(category)}>
                    View Products <ArrowRight size={14} />
                </button>
            </div>
        </div>
    );
};

export default CategoryCard;