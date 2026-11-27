import React from "react";
import type { User } from "@/types/accounts";
import { UserAvatar } from "../common/UserAvatar";
import UserStatusBadge from "../users/UserStatusBadge";

interface ProfileHeaderProps {
    user: User;
    onEditClick?: () => void;
}

const ProfileHeader: React.FC<ProfileHeaderProps> = ({ user, onEditClick }) => {
    return (
        <div className="acc-profile-header">
            <div className="acc-profile-header-info">
                <UserAvatar user={user} size="xl" />
                <div className="acc-profile-header-text">
                    <h2>{user.first_name} {user.last_name}</h2>
                    <p className="acc-text-muted">@{user.username}</p>
                    <div className="acc-profile-header-badges">
                        <UserStatusBadge status={user.status} />
                        {user.is_email_verified && (
                            <span className="acc-badge acc-badge-success">Verified</span>
                        )}
                    </div>
                </div>
            </div>
            {onEditClick && (
                <button className="acc-btn-secondary" onClick={onEditClick}>
                    Edit Profile
                </button>
            )}
        </div>
    );
};

export default ProfileHeader;