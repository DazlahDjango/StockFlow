// frontend/src/components/catalog/common/DecimalInput.tsx

import { useEffect, useState } from "react";
import { normalizeDecimalInput } from "@/utils/catalog";

export interface DecimalInputProps extends Omit<React.InputHTMLAttributes<HTMLInputElement>, "onChange" | "value"> {
    value: string;
    onChange: (value: string) => void;
    precision?: number;
}

export const DecimalInput = ({
    value,
    onChange,
    precision = 6,
    className = "",
    ...props
}: DecimalInputProps) => {
    const [localValue, setLocalValue] = useState(value);

    useEffect(() => {
        setLocalValue(value);
    }, [value]);

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const raw = e.target.value;
        const normalized = normalizeDecimalInput(raw, precision);
        setLocalValue(normalized);
        onChange(normalized);
    };

    return (
        <input
            type="text"
            inputMode="decimal"
            className={`cat-input ${className}`.trim()}
            value={localValue}
            onChange={handleChange}
            {...props}
        />
    );
};

export default DecimalInput;