import React, { forwardRef, type InputHTMLAttributes } from "react";

interface CheckboxProps extends InputHTMLAttributes<HTMLInputElement> {
    label: string;
}

export const Checkbox = forwardRef<HTMLInputElement, CheckboxProps>(
    ({ label, className = "", ...props }, ref) => {
        return (
            <label className={`sf-checkbox-label ${className}`}>
                <input ref={ref} type="checkbox" className="sf-checkbox" {...props} />
                <span>{label}</span>
            </label>
        );
    }
);
Checkbox.displayName = "Checkbox";
export default Checkbox;