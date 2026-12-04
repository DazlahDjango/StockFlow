import React, { forwardRef, type SelectHTMLAttributes } from "react";
import { LuChevronDown } from "react-icons/lu";

interface SelectProps extends SelectHTMLAttributes<HTMLSelectElement> {
    label?: string;
    error?: string;
}

export const Select = forwardRef<HTMLSelectElement, SelectProps>(
    ({ label, error, children, className = "", id, ...props }, ref) => {
        const selectId = id || `select-${Math.random().toString(36).substr(2, 9)}`;

        return (
            <div className="sf-input-group">
                {label && <label htmlFor={selectId} className="sf-input-label">{label}</label>}
                <div className={`sf-input-wrapper sf-select-wrapper ${error ? "sf-input-error" : ""}`}>
                    <select
                        ref={ref}
                        id={selectId}
                        className={`sf-input-field sf-select-field ${className}`}
                        {...props}
                    >
                        {children}
                    </select>
                    <LuChevronDown className="sf-select-chevron" size={16} />
                </div>
                {error && <span className="sf-input-error-text">{error}</span>}
            </div>
        );
    }
);
Select.displayName = "Select";
export default Select;