import React from "react";
import { LuLock } from "react-icons/lu";
import type { Role } from "@/types/accounts";
import "./common.css";

interface RoleBadgeProps {
    role: Pick<Role, "name" | "is_system">;
}

export const RoleBadge: React.FC<RoleBadgeProps> = ({ role }) => {
    return (
        <span className={`sf-badge ${role.is_system ? "sf-badge-system" : "sf-badge-neutral"}`}>
            {role.is_system && <LuLock className="mr-1" size={12} aria-hidden="true" />}
            {role.name}
        </span>
    );
};

export default RoleBadge;