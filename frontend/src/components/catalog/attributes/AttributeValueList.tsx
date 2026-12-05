// frontend/src/components/catalog/attributes/AttributeValueList.tsx

import type { ProductAttributeValue } from "@/types/catalog";
import { Trash2, Tag } from "lucide-react";
import { CatalogEmptyState } from "../common";

export interface AttributeValueListProps {
    values: ProductAttributeValue[];
    onDelete: (value: ProductAttributeValue) => void;
}

export const AttributeValueList = ({ values, onDelete }: AttributeValueListProps) => {
    if (!values || values.length === 0) {
        return (
            <CatalogEmptyState
                title="No attributes assigned"
                description="This product doesn't have any attributes assigned yet."
                icon={<Tag size={40} className="cat-text-muted" />}
            />
        );
    }

    const getDisplayValue = (val: ProductAttributeValue) => {
        if (val.value_text) return val.value_text;
        if (val.value_number !== null) return val.value_number;
        if (val.value_boolean !== null) return val.value_boolean ? "True" : "False";
        if (val.value_date) return new Date(val.value_date).toLocaleDateString();
        if (val.value_datetime) return new Date(val.value_datetime).toLocaleString();
        return "—";
    };

    return (
        <div className="cat-attribute-value-list">
            {values.map((val) => (
                <div key={val.id} className="cat-attribute-value-item">
                    <div className="cat-attribute-value-left">
                        <span className="cat-attribute-code">{val.attribute_code}</span>
                        <span className="cat-attribute-name">{val.attribute_name}</span>
                    </div>
                    <div className="cat-attribute-value-right">
                        <span className="cat-attribute-value-display">{getDisplayValue(val)}</span>
                        <button
                            className="cat-icon-btn cat-text-danger"
                            onClick={() => onDelete(val)}
                            title="Remove Value"
                        >
                            <Trash2 size={16} />
                        </button>
                    </div>
                </div>
            ))}
        </div>
    );
};

export default AttributeValueList;