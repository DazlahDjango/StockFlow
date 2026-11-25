import React from "react";
import { LuMail, LuShield, LuCalendar } from "react-icons/lu";
import type { User } from "@/types/accounts";
import { UserAvatar } from "../common/UserAvatar";
import UserStatusBadge from "./UserStatusBadge";
import { LastSeenText } from "../common/LastSeenText";

interface UserCardProps {
    user: User;
    onClick?: (user: User) => void;
}

const UserCard: React.FC<UserCardProps> = ({ user, onClick }) => {
    return (
        <div
            className={`acc-user-card ${onClick ? "acc-cursor-pointer" : ""}`}
            onClick={() => onClick?.(user)}
        >
            <div className="acc-user-card-header">
                <UserAvatar user={user} size="lg" />
                <div className="acc-user-card-title">
                    <h4>{user.first_name} {user.last_name}</h4>
                    <span className="acc-text-muted">@{user.username}</span>
                </div>
                <UserStatusBadge status={user.status} />
            </div>

            <div className="acc-user-card-body">
                <div className="acc-user-meta-item">
                    <LuMail size={16} className="acc-text-muted" />
                    <span>{user.email}</span>
                </div>
                <div className="acc-user-meta-item">
                    <LuShield size={16} className="acc-text-muted" />
                    <span>{user.is_mfa_enabled ? "MFA Active" : "MFA Disabled"}</span>
                </div>
                <div className="acc-user-meta-item">
                    <LuCalendar size={16} className="acc-text-muted" />
                    <span>Joined {new Date(user.created_at).toLocaleDateString()}</span>
                </div>
            </div>

            <div className="acc-user-card-footer">
                <span className="acc-text-muted text-xs">Last seen:</span>
                <LastSeenText dateString={user.last_login_at} />
            </div>
        </div>
    );
};

export default UserCard;