import React, { forwardRef, type InputHTMLAttributes } from "react";

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
    label?: string;
    error?: string;
    helperText?: string;
    leftIcon?: React.ReactNode;
    rightIcon?: React.ReactNode;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
    ({ label, error, helperText, leftIcon, rightIcon, className = "", id, ...props }, ref) => {
        const inputId = id || `input-${Math.random().toString(36).substr(2, 9)}`;

        return (
            <div className="sf-input-group">
                {label && <label htmlFor={inputId} className="sf-input-label">{label}</label>}
                <div className={`sf-input-wrapper ${error ? "sf-input-error" : ""}`}>
                    {leftIcon && <span className="sf-input-icon-left">{leftIcon}</span>}
                    <input
                        ref={ref}
                        id={inputId}
                        className={`sf-input-field ${leftIcon ? "sf-pl-10" : ""} ${rightIcon ? "sf-pr-10" : ""} ${className}`}
                        {...props}
                    />
                    {rightIcon && <span className="sf-input-icon-right">{rightIcon}</span>}
                </div>
                {error && <span className="sf-input-error-text">{error}</span>}
                {!error && helperText && <span className="sf-input-helper">{helperText}</span>}
            </div>
        );
    }
);
Input.displayName = "Input";
export default Input;