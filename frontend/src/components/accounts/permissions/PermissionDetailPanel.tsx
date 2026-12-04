import React from "react";
import { LuX, LuLock, LuShield, LuCheck } from "react-icons/lu";
import type { Permission, Role } from "@/types/accounts";
import { PermissionBadge } from "../common/PermissionBadge";

interface PermissionDetailPanelProps {
    permission: Permission | null;
    rolesWithPermission: Role[];
    onClose: () => void;
}

const PermissionDetailPanel: React.FC<PermissionDetailPanelProps> = ({ permission, rolesWithPermission, onClose }) => {
    if (!permission) return null;

    return (
        <div className="acc-drawer-overlay" onClick={onClose}>
            <div className="acc-drawer" onClick={(e) => e.stopPropagation()}>
                <div className="acc-drawer-header">
                    <h3>Permission Details</h3>
                    <button className="acc-icon-btn" onClick={onClose}>
                        <LuX size={20} />
                    </button>
                </div>

                <div className="acc-drawer-body">
                    <div className="acc-detail-group">
                        <span className="acc-detail-label">Name</span>
                        <span className="acc-detail-value">{permission.name}</span>
                    </div>

                    <div className="acc-detail-group">
                        <span className="acc-detail-label">Code</span>
                        <PermissionBadge permission={permission} />
                    </div>

                    <div className="acc-detail-group">
                        <span className="acc-detail-label">Description</span>
                        <p className="acc-text-secondary text-sm">
                            {permission.description || "No description provided."}
                        </p>
                    </div>

                    <div className="acc-detail-group">
                        <span className="acc-detail-label">Type</span>
                        <span className="flex items-center gap-2 text-sm text-[var(--sf-text)]">
                            {permission.is_system ? <><LuLock size={14} /> System Permission</> : <><LuShield size={14} /> Custom Permission</>}
                        </span>
                    </div>

                    <hr className="acc-divider" />

                    <div className="acc-detail-group">
                        <span className="acc-detail-label">Assigned to Roles ({rolesWithPermission.length})</span>
                        {rolesWithPermission.length > 0 ? (
                            <ul className="acc-role-list-mini">
                                {rolesWithPermission.map(role => (
                                    <li key={role.id} className="acc-role-list-item">
                                        <LuCheck size={14} className="acc-text-success" />
                                        <span>{role.name}</span>
                                    </li>
                                ))}
                            </ul>
                        ) : (
                            <p className="acc-text-muted text-sm">This permission is not assigned to any roles.</p>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default PermissionDetailPanel;