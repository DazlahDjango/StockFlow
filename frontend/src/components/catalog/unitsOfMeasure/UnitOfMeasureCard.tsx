// frontend/src/components/catalog/unitsOfMeasure/UnitOfMeasureCard.tsx

import { useState } from "react";
import type { UnitOfMeasure } from "@/types/catalog";
import { CatalogStatusBadge } from "../common";
import { Ruler, MoreVertical, Pencil, Trash2, ArrowRight } from "lucide-react";

export interface UnitOfMeasureCardProps {
    uom: UnitOfMeasure;
    onEdit: (uom: UnitOfMeasure) => void;
    onDelete: (uom: UnitOfMeasure) => void;
}

export const UnitOfMeasureCard = ({ uom, onEdit, onDelete }: UnitOfMeasureCardProps) => {
    const [showMenu, setShowMenu] = useState(false);

    return (
        <div className="cat-card">
            <div className="cat-card-header">
                <div className="cat-card-icon-wrapper">
                    <Ruler size={20} className="cat-text-primary" />
                </div>
                <div className="cat-card-title-group">
                    <h3 className="cat-card-title">{uom.name}</h3>
                    <span className="cat-card-slug">{uom.code}</span>
                </div>
                <div className="cat-card-menu-container">
                    <button className="cat-icon-btn" onClick={() => setShowMenu(!showMenu)}>
                        <MoreVertical size={18} />
                    </button>
                    {showMenu && (
                        <div className="cat-dropdown-menu cat-dropdown-right">
                            <button onClick={() => { setShowMenu(false); onEdit(uom); }}>
                                <Pencil size={14} /> Edit
                            </button>
                            <button onClick={() => { setShowMenu(false); onDelete(uom); }} className="cat-text-danger">
                                <Trash2 size={14} /> Delete
                            </button>
                        </div>
                    )}
                </div>
            </div>

            <div className="cat-card-body">
                <CatalogStatusBadge status={uom.status} />
                <span className="cat-card-depth capitalize">{uom.uom_type.replace("_", " ")}</span>
            </div>

            <div className="cat-card-footer">
                <span className="cat-card-symbol">Symbol: {uom.symbol || "—"}</span>
            </div>
        </div>
    );
};

export default UnitOfMeasureCard;