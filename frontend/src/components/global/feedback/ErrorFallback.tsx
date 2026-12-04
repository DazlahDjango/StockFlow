import React from "react";
import { LuTriangleAlert, LuRotateCw } from "react-icons/lu";
import Button from "../buttons/Button";

interface ErrorFallbackProps {
    error: Error | null;
    resetErrorBoundary?: () => void;
}

export const ErrorFallback: React.FC<ErrorFallbackProps> = ({ error, resetErrorBoundary }) => {
    return (
        <div className="sf-error-fallback">
            <div className="sf-error-icon-wrapper">
                <LuTriangleAlert size={48} className="sf-text-danger" />
            </div>
            <h2 className="sf-error-title">Something went wrong</h2>
            <p className="sf-error-message">
                {error?.message || "An unexpected error occurred. Please try again."}
            </p>
            <Button
                variant="primary"
                onClick={resetErrorBoundary || (() => window.location.reload())}
                leftIcon={<LuRotateCw size={16} />}
            >
                Try again
            </Button>
        </div>
    );
};

export default ErrorFallback;