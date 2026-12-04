import React from "react";
import { LuShield, LuLock, LuTrash2, LuPencil } from "react-icons/lu";
import type { Role } from "@/types/accounts";
import { RoleBadge } from "../common/RoleBadge";

interface RoleTableProps {
    roles: Role[];
    onEditClick: (role: Role) => void;
    onDeleteClick: (role: Role) => void;
}

const RoleTable: React.FC<RoleTableProps> = ({ roles, onEditClick, onDeleteClick }) => {
    return (
        <div className="acc-table-container">
            <table className="acc-table">
                <thead>
                    <tr>
                        <th>Role</th>
                        <th>Type</th>
                        <th>Permissions</th>
                        <th className="acc-th-actions"></th>
                    </tr>
                </thead>
                <tbody>
                    {roles.map((role) => (
                        <tr key={role.id} className="acc-tr">
                            <td>
                                <div className="acc-table-user-cell">
                                    <div className={role.is_system ? "acc-text-primary" : "acc-text-muted"}>
                                        {role.is_system ? <LuLock size={18} /> : <LuShield size={18} />}
                                    </div>
                                    <div className="acc-table-user-info">
                                        <span className="acc-table-user-name">{role.name}</span>
                                        <span className="acc-table-user-email">{role.code}</span>
                                    </div>
                                </div>
                            </td>
                            <td>
                                <RoleBadge role={role} />
                            </td>
                            <td>
                                <span className="acc-badge acc-badge-neutral">
                                    {role.permissions.length} assigned
                                </span>
                            </td>
                            <td className="acc-td-actions">
                                {!role.is_system && (
                                    <>
                                        <button
                                            className="acc-icon-btn"
                                            onClick={() => onEditClick(role)}
                                            title="Edit Role"
                                        >
                                            <LuPencil size={18} />
                                        </button>
                                        <button
                                            className="acc-icon-btn acc-text-danger"
                                            onClick={() => onDeleteClick(role)}
                                            title="Delete Role"
                                        >
                                            <LuTrash2 size={18} />
                                        </button>
                                    </>
                                )}
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default RoleTable;