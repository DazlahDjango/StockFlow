import React from "react";
import { LuShieldCheck, LuShieldAlert, LuKey, LuMonitor } from "react-icons/lu";
import "./common.css";

interface SecurityBadgeProps {
    type: "mfa_enabled" | "mfa_disabled" | "api_key" | "session";
    label?: string;
}

export const SecurityBadge: React.FC<SecurityBadgeProps> = ({ type, label }) => {
    const config = {
        mfa_enabled: { Icon: LuShieldCheck, text: label || "MFA Active", color: "var(--sf-success)" },
        mfa_disabled: { Icon: LuShieldAlert, text: label || "No MFA", color: "var(--sf-warning)" },
        api_key: { Icon: LuKey, text: label || "API Key", color: "var(--sf-text-secondary)" },
        session: { Icon: LuMonitor, text: label || "Session", color: "var(--sf-text-secondary)" },
    };

    const { Icon, text, color } = config[type];

    return (
        <span className="sf-badge" style={{ backgroundColor: "var(--sf-surface-elevated)", border: "1px solid var(--sf-border)" }}>
            <Icon size={14} style={{ color }} className="mr-1.5" aria-hidden="true" />
            <span style={{ color: "var(--sf-text)" }}>{text}</span>
        </span>
    );
};

export default SecurityBadge;