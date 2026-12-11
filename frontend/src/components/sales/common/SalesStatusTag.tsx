// frontend/src/components/sales/common/SalesStatusTag.tsx

import type { ReactNode } from "react";

export type StatusTone = "neutral" | "info" | "success" | "warning" | "danger";

export interface StatusDescriptor {
    label: string;
    tone: StatusTone;
}

interface SalesStatusTagProps {
    descriptor: StatusDescriptor;
    size?: "sm" | "md" | "lg";
    showDot?: boolean;
    icon?: ReactNode;
}

export const SalesStatusTag = ({ descriptor, size = "md", showDot = true, icon }: SalesStatusTagProps) => {
    const { label, tone } = descriptor;
    const toneClass = `sls-tag-${tone}`;
    const sizeClass = `sls-tag-${size}`;

    return (
        <span className={`sls-tag ${toneClass} ${sizeClass}`}>
            {icon ? <span className="sls-tag-icon">{icon}</span> : showDot ? <span className="sls-tag-dot" /> : null}
            <span className="sls-tag-label">{label}</span>
        </span>
    );
};

export default SalesStatusTag;