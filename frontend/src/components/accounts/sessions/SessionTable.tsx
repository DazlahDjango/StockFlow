import React from "react";
import { LuMonitor, LuSmartphone, LuTablet, LuTrash2 } from "react-icons/lu";
import type { Session } from "@/types/accounts";
import { LastSeenText } from "../common/LastSeenText";
import { StatusBadge } from "../common/StatusBadge";
import { UserAvatar } from "../common/UserAvatar";

interface SessionTableProps {
    sessions: Session[];
    onRevokeClick: (session: Session) => void;
    showUserColumn?: boolean;
    isRevoking?: boolean;
}

const SessionTable: React.FC<SessionTableProps> = ({ sessions, onRevokeClick, showUserColumn = true, isRevoking }) => {
    const getDeviceIcon = (type: string) => {
        if (type?.includes("mobile")) return <LuSmartphone size={16} />;
        if (type?.includes("tablet")) return <LuTablet size={16} />;
        return <LuMonitor size={16} />;
    };

    return (
        <div className="acc-table-container">
            <table className="acc-table">
                <thead>
                    <tr>
                        {showUserColumn && <th>User</th>}
                        <th>Device</th>
                        <th>IP / Location</th>
                        <th>Status</th>
                        <th>Last Active</th>
                        <th className="acc-th-actions"></th>
                    </tr>
                </thead>
                <tbody>
                    {sessions.map((session) => (
                        <tr key={session.id} className="acc-tr">
                            {showUserColumn && (
                                <td>
                                    {/* Note: Ideally, session API returns user details. If not, this might just be ID */}
                                    <span className="acc-text-secondary text-sm">{session.user_id.substring(0, 8)}...</span>
                                </td>
                            )}
                            <td>
                                <div className="acc-table-user-cell">
                                    <div className="acc-text-muted">
                                        {getDeviceIcon(session.device_type)}
                                    </div>
                                    <div className="acc-table-user-info">
                                        <span className="acc-table-user-name">{session.device_name || "Unknown"}</span>
                                        <span className="acc-table-user-email truncate max-w-[200px]" title={session.user_agent}>
                                            {session.user_agent || "No UA"}
                                        </span>
                                    </div>
                                </div>
                            </td>
                            <td>
                                <div className="acc-table-user-info">
                                    <span className="acc-table-user-name">{session.ip_address || "N/A"}</span>
                                    <span className="acc-table-user-email">{session.location || "Unknown"}</span>
                                </div>
                            </td>
                            <td>
                                <StatusBadge status={session.status} />
                                {session.is_current && <span className="acc-text-xs acc-text-primary ml-2 block">Current</span>}
                            </td>
                            <td>
                                <LastSeenText dateString={session.last_activity_at} />
                            </td>
                            <td className="acc-td-actions">
                                {!session.is_current && session.status === "active" && (
                                    <button
                                        className="acc-icon-btn acc-text-danger"
                                        onClick={() => onRevokeClick(session)}
                                        disabled={isRevoking}
                                        aria-label="Revoke session"
                                        title="Revoke Session"
                                    >
                                        <LuTrash2 size={18} />
                                    </button>
                                )}
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default SessionTable;