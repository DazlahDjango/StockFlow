import React from "react";
import { LuShield, LuLock, LuTrash2, LuPencil } from "react-icons/lu";
import type { Role } from "@/types/accounts";

interface RoleCardProps {
    role: Role;
    onEditClick?: (role: Role) => void;
    onDeleteClick?: (role: Role) => void;
}

const RoleCard: React.FC<RoleCardProps> = ({ role, onEditClick, onDeleteClick }) => {
    return (
        <div className={`acc-role-card ${role.is_system ? "acc-role-card-system" : ""}`}>
            <div className="acc-role-card-header">
                <div className={`acc-role-icon ${role.is_system ? "acc-text-primary" : "acc-text-secondary"}`}>
                    {role.is_system ? <LuLock size={24} /> : <LuShield size={24} />}
                </div>
                <div className="acc-role-title">
                    <h4>{role.name}</h4>
                    <span className="acc-role-code">{role.code}</span>
                </div>
            </div>

            <p className="acc-role-description">
                {role.description || "No description provided."}
            </p>

            <div className="acc-role-meta">
                <span className="acc-badge acc-badge-neutral">
                    {role.permissions.length} Permissions
                </span>
                {role.is_default && (
                    <span className="acc-badge acc-badge-success">Default</span>
                )}
            </div>

            {!role.is_system && (onEditClick || onDeleteClick) && (
                <div className="acc-role-card-actions">
                    {onEditClick && (
                        <button className="acc-btn-secondary acc-btn-sm w-full" onClick={() => onEditClick(role)}>
                            <LuPencil size={14} /> Edit
                        </button>
                    )}
                    {onDeleteClick && (
                        <button className="acc-btn-danger acc-btn-sm w-full" onClick={() => onDeleteClick(role)}>
                            <LuTrash2 size={14} /> Delete
                        </button>
                    )}
                </div>
            )}
        </div>
    );
};

export default RoleCard;