import React from "react";

interface SpinnerProps {
    size?: "sm" | "md" | "lg";
    className?: string;
}

export const Spinner: React.FC<SpinnerProps> = ({ size = "md", className = "" }) => {
    return <div className={`sf-spinner sf-spinner-${size} ${className}`} />;
};

export default Spinner;