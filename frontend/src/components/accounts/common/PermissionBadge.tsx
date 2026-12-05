import React from "react";
import type { Permission } from "@/types/accounts";

interface PermissionBadgeProps {
    permission: Pick<Permission, "code" | "is_system">;
}

export const PermissionBadge: React.FC<PermissionBadgeProps> = ({ permission }) => {
    return (
        <span
            className={`sf-badge-outline ${permission.is_system ? "border-(--sf-primary) text-(--sf-accent-soft)" : "border-(--sf-border) text-[var(--sf-text-secondary)]"}`}
        >
            {permission.code}
        </span>
    );
};

export default PermissionBadge;