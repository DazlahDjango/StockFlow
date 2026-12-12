// frontend/src/components/suppliers/suppliers/SupplierTagManager.tsx

import { useState } from "react";
import { SupplierTagChips } from "../common";
import { LuX } from "react-icons/lu";

interface SupplierTagManagerProps {
    tags: string[];
    onAdd: (tag: string) => void;
    onRemove: (tag: string) => void;
    isUpdating?: boolean;
}

const SupplierTagManager = ({ tags, onAdd, onRemove, isUpdating }: SupplierTagManagerProps) => {
    const [newTag, setNewTag] = useState("");

    const handleAdd = (e: React.FormEvent) => {
        e.preventDefault();
        if (newTag.trim()) {
            onAdd(newTag.trim());
            setNewTag("");
        }
    };

    return (
        <div className="sup-tag-manager">
            <SupplierTagChips tags={tags} maxVisible={10} />

            <form className="sup-inline-form sup-mt-4" onSubmit={handleAdd}>
                <input
                    type="text"
                    className="sup-input"
                    placeholder="Add a new tag..."
                    value={newTag}
                    onChange={(e) => setNewTag(e.target.value)}
                    disabled={isUpdating}
                />
                <button type="submit" className="sup-btn sup-btn--secondary" disabled={!newTag.trim() || isUpdating}>
                    Add
                </button>
            </form>

            <ul className="sup-list-group sup-mt-4">
                {tags.map(tag => (
                    <li key={tag} className="sup-list-item sup-list-item--action">
                        <span>{tag}</span>
                        <button className="sup-icon-btn sup-text-danger" onClick={() => onRemove(tag)} disabled={isUpdating}>
                            <LuX size={14} />
                        </button>
                    </li>
                ))}
            </ul>
        </div>
    );
};

export default SupplierTagManager;