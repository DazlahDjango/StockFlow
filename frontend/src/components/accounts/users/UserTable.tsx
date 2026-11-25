import React from "react";
import { LuEllipsisVertical, LuShieldCheck, LuShieldAlert } from "react-icons/lu";
import type { User } from "@/types/accounts";
import { UserAvatar } from "../common/UserAvatar";
import UserStatusBadge from "./UserStatusBadge";
import { LastSeenText } from "../common/LastSeenText";

interface UserTableProps {
    users: User[];
    selectedIds: Set<string>;
    onSelectAll: (checked: boolean) => void;
    onSelectRow: (id: string, checked: boolean) => void;
    onRowClick: (user: User) => void;
    onActionClick: (user: User) => void;
}

const UserTable: React.FC<UserTableProps> = ({
    users,
    selectedIds,
    onSelectAll,
    onSelectRow,
    onRowClick,
    onActionClick,
}) => {
    const allSelected = users.length > 0 && selectedIds.size === users.length;

    return (
        <div className="acc-table-container">
            <table className="acc-table">
                <thead>
                    <tr>
                        <th className="acc-th-checkbox">
                            <input
                                type="checkbox"
                                className="acc-checkbox"
                                checked={allSelected}
                                onChange={(e) => onSelectAll(e.target.checked)}
                            />
                        </th>
                        <th>User</th>
                        <th>Status</th>
                        <th>MFA</th>
                        <th>Last Active</th>
                        <th className="acc-th-actions"></th>
                    </tr>
                </thead>
                <tbody>
                    {users.map((user) => (
                        <tr
                            key={user.id}
                            className={`acc-tr ${selectedIds.has(user.id) ? "acc-tr-selected" : ""}`}
                            onClick={() => onRowClick(user)}
                        >
                            <td className="acc-td-checkbox" onClick={(e) => e.stopPropagation()}>
                                <input
                                    type="checkbox"
                                    className="acc-checkbox"
                                    checked={selectedIds.has(user.id)}
                                    onChange={(e) => onSelectRow(user.id, e.target.checked)}
                                />
                            </td>
                            <td>
                                <div className="acc-table-user-cell">
                                    <UserAvatar user={user} size="sm" />
                                    <div className="acc-table-user-info">
                                        <span className="acc-table-user-name">{user.first_name} {user.last_name}</span>
                                        <span className="acc-table-user-email">{user.email}</span>
                                    </div>
                                </div>
                            </td>
                            <td>
                                <UserStatusBadge status={user.status} />
                            </td>
                            <td>
                                {user.is_mfa_enabled ? (
                                    <span className="acc-badge acc-badge-success flex items-center gap-1 w-fit">
                                        <LuShieldCheck size={12} /> Active
                                    </span>
                                ) : (
                                    <span className="acc-badge acc-badge-warning flex items-center gap-1 w-fit">
                                        <LuShieldAlert size={12} /> Off
                                    </span>
                                )}
                            </td>
                            <td>
                                <LastSeenText dateString={user.last_login_at} />
                            </td>
                            <td className="acc-td-actions" onClick={(e) => e.stopPropagation()}>
                                <button
                                    className="acc-icon-btn"
                                    onClick={() => onActionClick(user)}
                                    aria-label="User actions"
                                >
                                    <LuEllipsisVertical size={18} />
                                </button>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default UserTable;