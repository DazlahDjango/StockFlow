import React from "react";
import type { UserStatus, SessionStatus, MFAStatus } from "@/types/accounts";
import "./common.css";

type BadgeStatus = UserStatus | SessionStatus | MFAStatus;

interface StatusBadgeProps {
    status: BadgeStatus;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
    // 1. Explicitly type the config so TS knows exactly what keys exist.
    const config: Record<BadgeStatus, { bg: string; text: string; border: string }> = {
        // UserStatus
        active: { bg: "rgba(52, 211, 153, 0.1)", text: "var(--sf-success)", border: "rgba(52, 211, 153, 0.2)" },
        pending: { bg: "rgba(251, 191, 36, 0.1)", text: "var(--sf-warning)", border: "rgba(251, 191, 36, 0.2)" },
        inactive: { bg: "var(--sf-surface-elevated)", text: "var(--sf-text-secondary)", border: "var(--sf-border)" },
        suspended: { bg: "rgba(251, 113, 133, 0.1)", text: "var(--sf-danger)", border: "rgba(251, 113, 133, 0.2)" },
        locked: { bg: "rgba(251, 113, 133, 0.1)", text: "var(--sf-danger)", border: "rgba(251, 113, 133, 0.2)" },
        archived: { bg: "var(--sf-surface-elevated)", text: "var(--sf-text-muted)", border: "var(--sf-border)" },

        // SessionStatus
        expired: { bg: "rgba(251, 113, 133, 0.1)", text: "var(--sf-danger)", border: "rgba(251, 113, 133, 0.2)" },
        revoked: { bg: "rgba(251, 113, 133, 0.1)", text: "var(--sf-danger)", border: "rgba(251, 113, 133, 0.2)" },
        logged_out: { bg: "var(--sf-surface-elevated)", text: "var(--sf-text-secondary)", border: "var(--sf-border)" },

        // MFAStatus
        disabled: { bg: "var(--sf-surface-elevated)", text: "var(--sf-text-secondary)", border: "var(--sf-border)" },
    };

    // 2. Safely fallback if a status is somehow passed that isn't in the map
    const style = config[status] || config.inactive;

    // 3. Capitalize and replace underscores (e.g. "logged_out" -> "Logged Out")
    const formatted = status.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());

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

export default StatusBadge;