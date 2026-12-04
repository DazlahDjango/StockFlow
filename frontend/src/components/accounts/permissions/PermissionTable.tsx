import React from "react";
import { LuLock, LuShield, LuInfo } from "react-icons/lu";
import type { Permission } from "@/types/accounts";
import { PermissionBadge } from "../common/PermissionBadge";

interface PermissionTableProps {
    permissions: Permission[];
    onRowClick?: (permission: Permission) => void;
}

const PermissionTable: React.FC<PermissionTableProps> = ({ permissions, onRowClick }) => {
    return (
        <div className="acc-table-container">
            <table className="acc-table">
                <thead>
                    <tr>
                        <th>Permission Name</th>
                        <th>Code</th>
                        <th>Resource</th>
                        <th>Action</th>
                        <th>Type</th>
                        <th className="acc-th-actions"></th>
                    </tr>
                </thead>
                <tbody>
                    {permissions.map((perm) => (
                        <tr key={perm.id} className="acc-tr" onClick={() => onRowClick?.(perm)}>
                            <td>
                                <div className="acc-table-user-cell">
                                    <div className="acc-text-muted">
                                        {perm.is_system ? <LuLock size={16} /> : <LuShield size={16} />}
                                    </div>
                                    <span className="acc-table-user-name">{perm.name}</span>
                                </div>
                            </td>
                            <td>
                                <PermissionBadge permission={perm} />
                            </td>
                            <td>
                                <span className="acc-badge acc-badge-neutral capitalize">
                                    {perm.resource.replace(/_/g, " ")}
                                </span>
                            </td>
                            <td>
                                <span className="acc-text-secondary text-sm capitalize">{perm.action}</span>
                            </td>
                            <td>
                                {perm.is_system ? (
                                    <span className="acc-badge acc-badge-primary">System</span>
                                ) : (
                                    <span className="acc-badge acc-badge-outline">Custom</span>
                                )}
                            </td>
                            <td className="acc-td-actions">
                                <button className="acc-icon-btn" title="View Details">
                                    <LuInfo size={18} />
                                </button>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default PermissionTable;