// frontend/src/components/sales/common/SalesFormField.tsx

import type { ReactNode } from "react";
import { AlertCircle } from "lucide-react";

interface SalesFormFieldProps {
    label: string;
    required?: boolean;
    error?: string;
    hint?: string;
    children: ReactNode;
    htmlFor?: string;
    className?: string;
}

export const SalesFormField = ({ label, required, error, hint, children, htmlFor, className = "" }: SalesFormFieldProps) => {
    return (
        <div className={`sls-form-field ${error ? "sls-has-error" : ""} ${className}`}>
            <label className="sls-form-label" htmlFor={htmlFor}>
                {label}
                {required && <span className="sls-required-mark" aria-hidden="true">*</span>}
            </label>
            <div className="sls-form-control">
                {children}
            </div>
            {error && (
                <div className="sls-form-error">
                    <AlertCircle size={14} />
                    <span>{error}</span>
                </div>
            )}
            {!error && hint && <div className="sls-form-hint">{hint}</div>}
        </div>
    );
};

export default SalesFormField;