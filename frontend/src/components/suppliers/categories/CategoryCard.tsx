// frontend/src/components/suppliers/categories/CategoryCard.tsx

import type { SupplierCategoryListItem } from "@/types/suppliers";
import { LuFolder, LuPencil, LuTrash2, LuMoveRight } from "react-icons/lu";

interface CategoryCardProps {
    category: SupplierCategoryListItem;
    onEdit?: () => void;
    onDelete?: () => void;
    onMove?: () => void;
    onClick?: () => void;
}

const CategoryCard = ({ category, onEdit, onDelete, onMove, onClick }: CategoryCardProps) => {
    return (
        <div className={`sup-card sup-card--compact ${onClick ? "sup-card--interactive" : ""}`} onClick={onClick}>
            <div className="sup-card__header">
                <div className="sup-card__title-group">
                    <div className="sup-flex-align-center sup-gap-2">
                        <LuFolder size={16} className="sup-text-primary" />
                        <span className="sup-card__title">{category.name}</span>
                    </div>
                    <span className="sup-card__subtitle">{category.slug}</span>
                </div>
                <div className="sup-table__actions">
                    {onMove && (
                        <button type="button" className="sup-icon-btn" onClick={(e) => { e.stopPropagation(); onMove(); }} title="Move Category">
                            <LuMoveRight size={14} />
                        </button>
                    )}
                    {onEdit && (
                        <button type="button" className="sup-icon-btn" onClick={(e) => { e.stopPropagation(); onEdit(); }} title="Edit">
                            <LuPencil size={14} />
                        </button>
                    )}
                    {onDelete && (
                        <button type="button" className="sup-icon-btn sup-text-danger" onClick={(e) => { e.stopPropagation(); onDelete(); }} title="Delete">
                            <LuTrash2 size={14} />
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
};

export default CategoryCard;