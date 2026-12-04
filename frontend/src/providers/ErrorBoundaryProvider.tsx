import React, { Component, type ErrorInfo, type ReactNode } from "react";
import { ErrorFallback } from "@/components/global/feedback/ErrorFallback";

interface ErrorBoundaryProviderProps {
    children: ReactNode;
}

interface ErrorBoundaryState {
    hasError: boolean;
    error: Error | null;
}

export class ErrorBoundaryProvider extends Component<ErrorBoundaryProviderProps, ErrorBoundaryState> {
    public state: ErrorBoundaryState = {
        hasError: false,
        error: null,
    };

    static getDerivedStateFromError(error: Error): ErrorBoundaryState {
        return { hasError: true, error };
    }

    componentDidCatch(error: Error, errorInfo: ErrorInfo) {
        // Log the error to an error reporting service (Sentry, Datadog, etc.)
        console.error("Uncaught error:", error, errorInfo);
    }

    render() {
        if (this.state.hasError) {
            return (
                <ErrorFallback
                    error={this.state.error}
                    resetErrorBoundary={() => this.setState({ hasError: false, error: null })}
                />
            );
        }

        return this.props.children;
    }
}

export default ErrorBoundaryProvider;