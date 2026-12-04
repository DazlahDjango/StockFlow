import React, { type ReactNode } from "react";

interface EmptyStateProps {
    icon?: ReactNode;
    title: string;
    description?: string;
    action?: ReactNode;
}

export const EmptyState: React.FC<EmptyStateProps> = ({ icon, title, description, action }) => {
    return (
        <div
            className="flex flex-col items-center justify-center p-12 text-center rounded-lg border border-dashed"
            style={{
                backgroundColor: "var(--sf-surface)",
                borderColor: "var(--sf-border)",
            }}
        >
            {icon && <div style={{ color: "var(--sf-text-muted)" }} className="mb-4">{icon}</div>}
            <h3 style={{ color: "var(--sf-text)", fontSize: "16px", fontWeight: 600 }}>{title}</h3>
            {description && <p style={{ color: "var(--sf-text-secondary)", fontSize: "14px" }} className="mt-2 max-w-sm">{description}</p>}
            {action && <div className="mt-6">{action}</div>}
        </div>
    );
};

export default EmptyState;