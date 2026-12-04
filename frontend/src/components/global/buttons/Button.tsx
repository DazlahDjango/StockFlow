import React, { type ButtonHTMLAttributes, type ReactNode } from "react";
import { LuLoader } from "react-icons/lu";

export type ButtonVariant = "primary" | "secondary" | "danger" | "ghost" | "outline";
export type ButtonSize = "sm" | "md" | "lg";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
    variant?: ButtonVariant;
    size?: ButtonSize;
    isLoading?: boolean;
    leftIcon?: ReactNode;
    rightIcon?: ReactNode;
}

export const Button: React.FC<ButtonProps> = ({
    children,
    variant = "primary",
    size = "md",
    isLoading = false,
    leftIcon,
    rightIcon,
    className = "",
    disabled,
    ...props
}) => {
    const baseClass = "sf-btn";
    const variantClass = `sf-btn-${variant}`;
    const sizeClass = `sf-btn-${size}`;

    return (
        <button
            className={`${baseClass} ${variantClass} ${sizeClass} ${className}`}
            disabled={disabled || isLoading}
            {...props}
        >
            {isLoading && <LuLoader className="sf-spin" size={16} />}
            {!isLoading && leftIcon && <span className="sf-btn-icon">{leftIcon}</span>}
            {children}
            {!isLoading && rightIcon && <span className="sf-btn-icon">{rightIcon}</span>}
        </button>
    );
};

export default Button;