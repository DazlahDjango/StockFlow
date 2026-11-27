import React from "react";
import { LuSmartphone, LuMail, LuKey, LuTrash2 } from "react-icons/lu";
import type { MFADevice } from "@/types/accounts";
import { LastSeenText } from "../common/LastSeenText";
import { SecurityBadge } from "../common/SecurityBadge";

interface MfaDeviceTableProps {
    devices: MFADevice[];
    onRemoveClick: (device: MFADevice) => void;
    showUserColumn?: boolean;
    isRemoving?: boolean;
}

const MfaDeviceTable: React.FC<MfaDeviceTableProps> = ({ devices, onRemoveClick, showUserColumn = true, isRemoving }) => {
    const getIcon = (type: string) => {
        if (type === "totp") return <LuSmartphone size={16} />;
        if (type === "email") return <LuMail size={16} />;
        return <LuKey size={16} />;
    };

    return (
        <div className="acc-table-container">
            <table className="acc-table">
                <thead>
                    <tr>
                        {showUserColumn && <th>User</th>}
                        <th>Device / Type</th>
                        <th>Status</th>
                        <th>Last Used</th>
                        <th className="acc-th-actions"></th>
                    </tr>
                </thead>
                <tbody>
                    {devices.map((device) => (
                        <tr key={device.id} className="acc-tr">
                            {showUserColumn && (
                                <td>
                                    <span className="acc-text-secondary text-sm">{device.user_id.substring(0, 8)}...</span>
                                </td>
                            )}
                            <td>
                                <div className="acc-table-user-cell">
                                    <div className="acc-text-muted">
                                        {getIcon(device.mfa_type)}
                                    </div>
                                    <div className="acc-table-user-info">
                                        <span className="acc-table-user-name">{device.name || device.mfa_type.toUpperCase()}</span>
                                        {device.is_primary && <span className="acc-text-xs acc-text-primary">Primary Device</span>}
                                    </div>
                                </div>
                            </td>
                            <td>
                                {device.is_confirmed ? (
                                    <SecurityBadge type="mfa_enabled" label="Active" />
                                ) : (
                                    <SecurityBadge type="mfa_disabled" label="Unconfirmed" />
                                )}
                            </td>
                            <td>
                                <LastSeenText dateString={device.last_used_at} fallback="Never used" />
                            </td>
                            <td className="acc-td-actions">
                                <button
                                    className="acc-icon-btn acc-text-danger"
                                    onClick={() => onRemoveClick(device)}
                                    disabled={isRemoving}
                                    aria-label="Remove MFA device"
                                    title="Remove Device"
                                >
                                    <LuTrash2 size={18} />
                                </button>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default MfaDeviceTable;