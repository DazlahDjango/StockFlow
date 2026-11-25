import React from "react";
import { UserStatus, SessionStatus, MFAStatus } from "@/types/accounts";
import "./common.css";

type BadgeStatus = UserStatus | SessionStatus | MFAStatus;

interface StatusBadgeProps {
    status: BadgeStatus;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
    const config: Record<string, { bg: string; text: string; border: string }> = {
        active: { bg: "rgba(52, 211, 153, 0.1)", text: "var(--sf-success)", border: "rgba(52, 211, 153, 0.2)" },
        pending: { bg: "rgba(251, 191, 36, 0.1)", text: "var(--sf-warning)", border: "rgba(251, 191, 36, 0.2)" },
        inactive: { bg: "var(--sf-surface-elevated)", text: "var(--sf-text-secondary)", border: "var(--sf-border)" },
        disabled: { bg: "var(--sf-surface-elevated)", text: "var(--sf-text-secondary)", border: "var(--sf-border)" },
        logged_out: { bg: "var(--sf-surface-elevated)", text: "var(--sf-text-secondary)", border: "var(--sf-border)" },
        suspended: { bg: "rgba(251, 113, 133, 0.1)", text: "var(--sf-danger)", border: "rgba(251, 113, 133, 0.2)" },
        locked: { bg: "rgba(251, 113, 133, 0.1)", text: "var(--sf-danger)", border: "rgba(251, 113, 133, 0.2)" },
        revoked: { bg: "rgba(251, 113, 133, 0.1)", text: "var(--sf-danger)", border: "rgba(251, 113, 133, 0.2)" },
        expired: { bg: "rgba(251, 113, 133, 0.1)", text: "var(--sf-danger)", border: "rgba(251, 113, 133, 0.2)" },
    };

    const style = config[status] || config.inactive;
    const formatted = status.replace("_", " ");

    return (
        <span
            className="sf-badge"
            style={{
                backgroundColor: style.bg,
                color: style.text,
                border: `1px solid ${style.border}`,
            }}
        >
            {formatted}
        </span>
    );
};