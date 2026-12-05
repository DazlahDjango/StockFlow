// frontend/src/components/catalog/attributes/ProductAttributeCard.tsx

import type { ProductAttribute } from "@/types/catalog";
import { CatalogStatusBadge } from "../common";
import { Tag, MoreVertical, Pencil, Trash2 } from "lucide-react";
import { useState } from "react";

export interface ProductAttributeCardProps {
    attribute: ProductAttribute;
    onEdit: (attr: ProductAttribute) => void;
    onDelete: (attr: ProductAttribute) => void;
}

export const ProductAttributeCard = ({ attribute, onEdit, onDelete }: ProductAttributeCardProps) => {
    const [showMenu, setShowMenu] = useState(false);

    return (
        <div className="cat-card">
            <div className="cat-card-header">
                <div className="cat-card-icon-wrapper">
                    <Tag size={20} className="cat-text-primary" />
                </div>
                <div className="cat-card-title-group">
                    <h3 className="cat-card-title">{attribute.name}</h3>
                    <span className="cat-card-slug">{attribute.code}</span>
                </div>
                <div className="cat-card-menu-container">
                    <button className="cat-icon-btn" onClick={() => setShowMenu(!showMenu)}>
                        <MoreVertical size={18} />
                    </button>
                    {showMenu && (
                        <div className="cat-dropdown-menu cat-dropdown-right">
                            <button onClick={() => { setShowMenu(false); onEdit(attribute); }}><Pencil size={14} /> Edit</button>
                            <button onClick={() => { setShowMenu(false); onDelete(attribute); }} className="cat-text-danger"><Trash2 size={14} /> Delete</button>
                        </div>
                    )}
                </div>
            </div>
            <div className="cat-card-body">
                <CatalogStatusBadge status={attribute.status} />
                <span className="cat-card-depth capitalize">{attribute.value_type.replace("_", " ")}</span>
            </div>
            <div className="cat-card-footer">
                <span className="cat-card-symbol">Scope: {attribute.scope}</span>
            </div>
        </div>
    );
};
export default ProductAttributeCard;