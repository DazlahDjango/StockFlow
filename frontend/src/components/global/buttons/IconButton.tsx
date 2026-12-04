import React, { type ButtonHTMLAttributes } from "react";

interface IconButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
    variant?: "primary" | "danger" | "ghost";
    size?: "sm" | "md";
}

export const IconButton: React.FC<IconButtonProps> = ({
    children,
    variant = "ghost",
    size = "md",
    className = "",
    ...props
}) => {
    return (
        <button
            className={`sf-icon-btn sf-icon-btn-${variant} sf-icon-btn-${size} ${className}`}
            {...props}
        >
            {children}
        </button>
    );
};

export default IconButton;