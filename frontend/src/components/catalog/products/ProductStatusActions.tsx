// frontend/src/components/catalog/products/ProductStatusActions.tsx

import { useState } from "react";
import type { Product } from "@/types/catalog";
import { MoreHorizontal, PlayCircle, StopCircle, Archive, RotateCcw, XCircle } from "lucide-react";

export interface ProductStatusActionsProps {
    product: Product;
    onPublish: (p: Product) => void;
    onDiscontinue: (p: Product) => void;
    onArchive: (p: Product) => void;
    onRestore: (p: Product) => void;
    onActivate: (p: Product) => void;
    onDeactivate: (p: Product) => void;
}

export const ProductStatusActions = ({ product, onPublish, onDiscontinue, onArchive, onRestore, onActivate, onDeactivate }: ProductStatusActionsProps) => {
    const [isOpen, setIsOpen] = useState(false);

    return (
        <div className="cat-dropdown-container">
            <button className="cat-btn cat-btn-secondary" onClick={() => setIsOpen(!isOpen)}>
                Actions <MoreHorizontal size={16} />
            </button>
            {isOpen && (
                <div className="cat-dropdown-menu">
                    {product.status === "draft" && (
                        <button onClick={() => { setIsOpen(false); onPublish(product); }}>
                            <PlayCircle size={14} className="cat-text-success" /> Publish
                        </button>
                    )}
                    {product.status === "active" && (
                        <button onClick={() => { setIsOpen(false); onDeactivate(product); }}>
                            <StopCircle size={14} className="cat-text-warning" /> Deactivate
                        </button>
                    )}
                    {product.status === "inactive" && (
                        <button onClick={() => { setIsOpen(false); onActivate(product); }}>
                            <PlayCircle size={14} className="cat-text-success" /> Activate
                        </button>
                    )}
                    {product.status !== "archived" && (
                        <button onClick={() => { setIsOpen(false); onArchive(product); }}>
                            <Archive size={14} /> Archive
                        </button>
                    )}
                    {product.status !== "archived" && product.lifecycle_stage === "active" && (
                        <button onClick={() => { setIsOpen(false); onDiscontinue(product); }}>
                            <XCircle size={14} className="cat-text-danger" /> Discontinue
                        </button>
                    )}
                    {product.status === "archived" && (
                        <button onClick={() => { setIsOpen(false); onRestore(product); }}>
                            <RotateCcw size={14} /> Restore
                        </button>
                    )}
                </div>
            )}
        </div>
    );
};

export default ProductStatusActions;