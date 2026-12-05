// frontend/src/components/catalog/variants/VariantAttributesEditor.tsx

import { useState } from "react";
import type { ProductAttribute, ProductAttributeValue } from "@/types/catalog";
import { AttributeValueInput } from "../attributes";
import { Check, Loader2, Tag } from "lucide-react";

export interface VariantAttributesEditorProps {
    attributes: ProductAttribute[];
    currentValues: ProductAttributeValue[];
    isSaving: boolean;
    onSaveValue: (attributeId: string, value: any) => Promise<void>;
}

export const VariantAttributesEditor = ({ attributes, currentValues, isSaving, onSaveValue }: VariantAttributesEditorProps) => {
    const [savingId, setSavingId] = useState<string | null>(null);

    const handleSave = async (attributeId: string, value: any) => {
        setSavingId(attributeId);
        try {
            await onSaveValue(attributeId, value);
        } finally {
            setSavingId(null);
        }
    };

    const getValueForAttribute = (attrId: string) => {
        const val = currentValues.find(v => v.attribute === attrId);
        if (!val) return "";
        if (val.value_text) return val.value_text;
        if (val.value_number !== null) return val.value_number;
        if (val.value_boolean !== null) return val.value_boolean;
        if (val.value_date) return val.value_date;
        if (val.value_datetime) return val.value_datetime;
        return "";
    };

    if (!attributes || attributes.length === 0) {
        return (
            <div className="cat-p-4 cat-text-muted cat-text-center">
                No variant attributes defined in this tenant.
            </div>
        );
    }

    return (
        <div className="cat-variant-attributes-editor">
            <h3 className="cat-section-title"><Tag size={16} /> Variant Attributes</h3>
            <div className="cat-attributes-form-grid">
                {attributes.map((attr) => {
                    const isAttrSaving = isSaving && savingId === attr.id;
                    return (
                        <div key={attr.id} className="cat-attribute-field">
                            <label className="cat-label">{attr.name} ({attr.code})</label>
                            <div className="cat-input-with-action">
                                <AttributeValueInput
                                    valueType={attr.value_type}
                                    value={getValueForAttribute(attr.id)}
                                    onChange={(val) => handleSave(attr.id, val)}
                                    disabled={isSaving}
                                />
                                {isAttrSaving && <Loader2 size={16} className="cat-spin cat-input-action-icon" />}
                                {!isAttrSaving && <Check size={16} className="cat-input-action-icon cat-text-success" />}
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
};

export default VariantAttributesEditor;