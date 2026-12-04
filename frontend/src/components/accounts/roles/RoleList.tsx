import React from "react";
import { LuShield } from "react-icons/lu";
import type { Role } from "@/types/accounts";
import { EmptyState } from "../common/EmptyState";
import RoleCard from "./RoleCard";
import RoleTable from "./RoleTable";

interface RoleListProps {
    roles: Role[];
    loading: boolean;
    viewMode?: "table" | "cards";
    onEditClick: (role: Role) => void;
    onDeleteClick: (role: Role) => void;
    onCreateClick: () => void;
}

const RoleList: React.FC<RoleListProps> = ({
    roles,
    loading,
    viewMode = "table",
    onEditClick,
    onDeleteClick,
    onCreateClick,
}) => {
    if (loading && roles.length === 0) {
        return (
            <div className="acc-flex-center acc-p-8">
                <div className="acc-spinner" />
                <span className="acc-ml-2 acc-text-secondary">Loading roles...</span>
            </div>
        );
    }

    if (roles.length === 0) {
        return (
            <EmptyState
                icon={<LuShield size={48} />}
                title="No custom roles"
                description="You haven't created any custom roles yet. System roles are managed by StockFlow."
                action={
                    <button className="acc-btn-primary" onClick={onCreateClick}>
                        Create Role
                    </button>
                }
            />
        );
    }

    return viewMode === "table" ? (
        <RoleTable roles={roles} onEditClick={onEditClick} onDeleteClick={onDeleteClick} />
    ) : (
        <div className="acc-roles-grid">
            {roles.map((role) => (
                <RoleCard key={role.id} role={role} onEditClick={onEditClick} onDeleteClick={onDeleteClick} />
            ))}
        </div>
    );
};

export default RoleList;