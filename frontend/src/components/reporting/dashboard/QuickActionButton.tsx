// frontend/src/components/reporting/dashboard/QuickActionButton.tsx

import type { ReactNode } from "react";

export interface QuickActionButtonProps {
    label: string;
    description?: string;
    icon: ReactNode;
    onClick: () => void;
    tone?: "default" | "primary";
    className?: string;
}

const QuickActionButton = ({ label, description, icon, onClick, tone = "default", className = "" }: QuickActionButtonProps) => (
    <button
        type="button"
        className={`rpt-quick-action rpt-quick-action--${tone} ${className}`.trim()}
        onClick={onClick}
    >
        <span className="rpt-quick-action__icon">{icon}</span>
        <span className="rpt-quick-action__text">
            <span className="rpt-quick-action__label">{label}</span>
            {description && <span className="rpt-quick-action__description">{description}</span>}
        </span>
    </button>
);

export default QuickActionButton;