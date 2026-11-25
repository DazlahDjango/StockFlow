import React from "react";
import { LuMail, LuUser, LuMapPin, LuShield, LuCalendar, LuPencil, LuKey } from "react-icons/lu";
import type { User } from "@/types/accounts";
import { UserAvatar } from "../common/UserAvatar";
import UserStatusBadge from "./UserStatusBadge";
import { LastSeenText } from "../common/LastSeenText";

interface UserDetailProps {
    user: User;
    onEdit: () => void;
    onResetPassword: () => void;
}

const UserDetail: React.FC<UserDetailProps> = ({ user, onEdit, onResetPassword }) => {
    return (
        <div className="acc-user-detail-container">
            <div className="acc-user-detail-header">
                <div className="acc-user-detail-profile">
                    <UserAvatar user={user} size="xl" />
                    <div>
                        <h2 className="acc-user-detail-name">{user.first_name} {user.last_name}</h2>
                        <p className="acc-text-muted">@{user.username}</p>
                        <div className="acc-mt-2">
                            <UserStatusBadge status={user.status} />
                        </div>
                    </div>
                </div>
                <div className="acc-user-detail-actions">
                    <button className="acc-btn-secondary" onClick={onResetPassword}>
                        <LuKey size={16} /> Reset Password
                    </button>
                    <button className="acc-btn-primary" onClick={onEdit}>
                        <LuPencil size={16} /> Edit Profile
                    </button>
                </div>
            </div>

            <div className="acc-user-detail-grid">
                <div className="acc-detail-item">
                    <LuMail className="acc-text-muted" size={18} />
                    <div>
                        <span className="acc-detail-label">Email</span>
                        <span className="acc-detail-value">{user.email}</span>
                    </div>
                </div>
                <div className="acc-detail-item">
                    <LuUser className="acc-text-muted" size={18} />
                    <div>
                        <span className="acc-detail-label">Role / Type</span>
                        <span className="acc-detail-value">{user.user_type}</span>
                    </div>
                </div>
                <div className="acc-detail-item">
                    <LuShield className="acc-text-muted" size={18} />
                    <div>
                        <span className="acc-detail-label">MFA Status</span>
                        <span className="acc-detail-value">{user.is_mfa_enabled ? "Enabled" : "Disabled"}</span>
                    </div>
                </div>
                <div className="acc-detail-item">
                    <LuMapPin className="acc-text-muted" size={18} />
                    <div>
                        <span className="acc-detail-label">Timezone</span>
                        <span className="acc-detail-value">{user.timezone || "Not set"}</span>
                    </div>
                </div>
                <div className="acc-detail-item">
                    <LuCalendar className="acc-text-muted" size={18} />
                    <div>
                        <span className="acc-detail-label">Joined</span>
                        <span className="acc-detail-value">{new Date(user.created_at).toLocaleDateString()}</span>
                    </div>
                </div>
                <div className="acc-detail-item">
                    <LuCalendar className="acc-text-muted" size={18} />
                    <div>
                        <span className="acc-detail-label">Last Login</span>
                        <span className="acc-detail-value"><LastSeenText dateString={user.last_login_at} /></span>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default UserDetail;