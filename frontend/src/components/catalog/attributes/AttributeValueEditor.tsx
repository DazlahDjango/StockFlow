// frontend/src/components/catalog/attributes/AttributeValueEditor.tsx

import { useState, useEffect } from "react";
import type { ProductAttribute, ProductAttributeValueCreatePayload } from "@/types/catalog";
import { AttributeValueInput } from "./AttributeValueInput";
import { Loader2 } from "lucide-react";

export interface AttributeValueEditorProps {
    attribute: ProductAttribute;
    initialValue?: any;
    isSaving: boolean;
    onSave: (value: any) => Promise<void>;
    onCancel: () => void;
}

export const AttributeValueEditor = ({ attribute, initialValue, isSaving, onSave, onCancel }: AttributeValueEditorProps) => {
    const [val, setVal] = useState<any>(initialValue || "");

    useEffect(() => {
        setVal(initialValue || "");
    }, [initialValue]);

    const handleSave = (e: React.FormEvent) => {
        e.preventDefault();
        onSave(val);
    };

    return (
        <form className="cat-attribute-editor" onSubmit={handleSave}>
            <div className="cat-form-group">
                <label className="cat-label">Value for {attribute.name} ({attribute.value_type})</label>
                <AttributeValueInput
                    valueType={attribute.value_type}
                    value={val}
                    onChange={setVal}
                    disabled={isSaving}
                />
            </div>
            <div className="cat-attribute-editor-actions">
                <button type="button" className="cat-btn cat-btn-secondary cat-btn-sm" onClick={onCancel} disabled={isSaving}>
                    Cancel
                </button>
                <button type="submit" className="cat-btn cat-btn-primary cat-btn-sm" disabled={isSaving}>
                    {isSaving ? <Loader2 size={14} className="cat-spin" /> : "Save Value"}
                </button>
            </div>
        </form>
    );
};

export default AttributeValueEditor;