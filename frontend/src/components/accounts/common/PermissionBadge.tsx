import React from "react";
import type { Permission } from "@/types/accounts";
import "./common.css";

interface PermissionBadgeProps {
    permission: Pick<Permission, "code" | "is_system">;
}

export const PermissionBadge: React.FC<PermissionBadgeProps> = ({ permission }) => {
    return (
        <span
            className={`sf-badge-outline ${permission.is_system ? "border-[var(--sf-primary)] text-[var(--sf-accent-soft)]" : "border-[var(--sf-border)] text-[var(--sf-text-secondary)]"}`}
        >
            {permission.code}
        </span>
    );
};

export default PermissionBadge;