// frontend/src/components/catalog/attributes/AttributeValueInput.tsx

import type { AttributeValueType } from "@/types/catalog";
import { DecimalInput } from "../common";

export interface AttributeValueInputProps {
    valueType: AttributeValueType;
    value: any;
    onChange: (value: any) => void;
    disabled?: boolean;
}

export const AttributeValueInput = ({ valueType, value, onChange, disabled }: AttributeValueInputProps) => {
    switch (valueType) {
        case "text":
            return (
                <input
                    type="text"
                    className="cat-input"
                    value={value || ""}
                    onChange={(e) => onChange(e.target.value)}
                    disabled={disabled}
                />
            );
        case "number":
        case "decimal":
            return (
                <DecimalInput
                    value={value || ""}
                    onChange={(val) => onChange(val)}
                    disabled={disabled}
                />
            );
        case "boolean":
            return (
                <label className="cat-checkbox-label">
                    <input
                        type="checkbox"
                        className="cat-checkbox"
                        checked={!!value}
                        onChange={(e) => onChange(e.target.checked)}
                        disabled={disabled}
                    />
                    <span>{value ? "Yes" : "No"}</span>
                </label>
            );
        case "date":
            return (
                <input
                    type="date"
                    className="cat-input"
                    value={value || ""}
                    onChange={(e) => onChange(e.target.value)}
                    disabled={disabled}
                />
            );
        case "datetime":
            return (
                <input
                    type="datetime-local"
                    className="cat-input"
                    value={value || ""}
                    onChange={(e) => onChange(e.target.value)}
                    disabled={disabled}
                />
            );
        case "color":
            return (
                <div className="cat-color-picker-wrapper">
                    <input
                        type="color"
                        className="cat-color-input"
                        value={value || "#000000"}
                        onChange={(e) => onChange(e.target.value)}
                        disabled={disabled}
                    />
                    <input
                        type="text"
                        className="cat-input"
                        value={value || "#000000"}
                        onChange={(e) => onChange(e.target.value)}
                        disabled={disabled}
                    />
                </div>
            );
        case "select":
            // Ideally, this maps to `attribute.allowed_values` but we don't have it here.
            // Assuming fallback to text for now if no options provided.
            return (
                <input
                    type="text"
                    className="cat-input"
                    value={value || ""}
                    onChange={(e) => onChange(e.target.value)}
                    disabled={disabled}
                />
            );
        default:
            return (
                <input
                    type="text"
                    className="cat-input"
                    value={value || ""}
                    onChange={(e) => onChange(e.target.value)}
                    disabled={disabled}
                />
            );
    }
};

export default AttributeValueInput;