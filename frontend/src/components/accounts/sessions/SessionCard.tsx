import React from "react";
import { LuMonitor, LuSmartphone, LuTablet, LuMapPin, LuClock, LuShieldAlert } from "react-icons/lu";
import type { Session } from "@/types/accounts";
import { LastSeenText } from "../common/LastSeenText";

interface SessionCardProps {
    session: Session;
    onRevokeClick?: (session: Session) => void;
    isRevoking?: boolean;
}

const SessionCard: React.FC<SessionCardProps> = ({ session, onRevokeClick, isRevoking }) => {
    const getDeviceIcon = () => {
        const type = session.device_type?.toLowerCase() || "";
        if (type.includes("mobile") || type.includes("phone")) return <LuSmartphone size={24} />;
        if (type.includes("tablet")) return <LuTablet size={24} />;
        return <LuMonitor size={24} />;
    };

    const isActive = session.status === "active";

    return (
        <div className={`acc-session-card ${session.is_current ? "acc-session-card-current" : ""}`}>
            <div className="acc-session-card-header">
                <div className="acc-session-icon">
                    {getDeviceIcon()}
                </div>
                <div className="acc-session-title">
                    <h4>{session.device_name || session.user_agent || "Unknown Device"}</h4>
                    {session.is_current && <span className="acc-badge acc-badge-success">Current Session</span>}
                </div>
            </div>

            <div className="acc-session-details">
                <div className="acc-session-detail-item">
                    <LuMapPin size={16} className="acc-text-muted" />
                    <span>{session.ip_address || "Unknown IP"} {session.location ? `(${session.location})` : ""}</span>
                </div>
                <div className="acc-session-detail-item">
                    <LuClock size={16} className="acc-text-muted" />
                    <span>Last active: <LastSeenText dateString={session.last_activity_at} /></span>
                </div>
            </div>

            {!session.is_current && onRevokeClick && (
                <div className="acc-session-card-actions">
                    <button
                        className="acc-btn-danger acc-btn-sm w-full"
                        onClick={() => onRevokeClick(session)}
                        disabled={isRevoking || !isActive}
                    >
                        <LuShieldAlert size={16} />
                        {isActive ? "Revoke Session" : "Revoked"}
                    </button>
                </div>
            )}
        </div>
    );
};

export default SessionCard;