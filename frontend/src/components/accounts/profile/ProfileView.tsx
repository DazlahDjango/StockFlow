import React, { useState } from "react";
import { LuMail, LuBriefcase, LuBuilding, LuGlobe, LuPhone, LuPencil } from "react-icons/lu";
import type { User, UserProfile, UserProfileUpdatePayload } from "@/types/accounts";
import ProfileHeader from "./ProfileHeader";
import AvatarUploader from "./AvatarUploader";
import AvatarRemoveDialog from "./AvatarRemoveDialog";
import ProfileEditForm from "./ProfileEditForm";

interface ProfileViewProps {
    user: User;
    profile: UserProfile;
    onUpdateProfile: (data: UserProfileUpdatePayload) => Promise<void>;
    onUploadAvatar: (file: File) => Promise<void>;
    onRemoveAvatar: () => Promise<void>;
    isUpdating?: boolean;
    isUploadingAvatar?: boolean;
}

const ProfileView: React.FC<ProfileViewProps> = ({
    user, profile, onUpdateProfile, onUploadAvatar, onRemoveAvatar, isUpdating, isUploadingAvatar
}) => {
    const [isEditing, setIsEditing] = useState(false);
    const [showRemoveAvatar, setShowRemoveAvatar] = useState(false);

    const handleUpdate = async (data: UserProfileUpdatePayload) => {
        await onUpdateProfile(data);
        setIsEditing(false);
    };

    const handleRemoveAvatar = async () => {
        await onRemoveAvatar();
        setShowRemoveAvatar(false);
    };

    return (
        <div className="acc-profile-container">
            <ProfileHeader
                user={user}
                onEditClick={!isEditing ? () => setIsEditing(true) : undefined}
            />

            <div className="acc-profile-grid">
                {/* Left Column: Avatar */}
                <div className="acc-profile-section acc-profile-avatar-section">
                    <h3 className="acc-section-title">Profile Picture</h3>
                    <AvatarUploader
                        user={user}
                        onUpload={onUploadAvatar}
                        onRemove={() => setShowRemoveAvatar(true)}
                        isUploading={isUploadingAvatar}
                    />
                </div>

                {/* Right Column: Details / Edit Form */}
                <div className="acc-profile-section">
                    <h3 className="acc-section-title">
                        {isEditing ? "Edit Details" : "Personal Information"}
                    </h3>

                    {isEditing ? (
                        <ProfileEditForm
                            profile={profile}
                            onSubmit={handleUpdate}
                            isLoading={isUpdating}
                            onCancel={() => setIsEditing(false)}
                        />
                    ) : (
                        <div className="acc-profile-details-grid">
                            <div className="acc-profile-detail">
                                <LuMail className="acc-text-muted" size={18} />
                                <div>
                                    <span className="acc-detail-label">Email</span>
                                    <span className="acc-detail-value">{user.email}</span>
                                </div>
                            </div>
                            <div className="acc-profile-detail">
                                <LuBriefcase className="acc-text-muted" size={18} />
                                <div>
                                    <span className="acc-detail-label">Job Title</span>
                                    <span className="acc-detail-value">{profile.job_title || "Not set"}</span>
                                </div>
                            </div>
                            <div className="acc-profile-detail">
                                <LuBuilding className="acc-text-muted" size={18} />
                                <div>
                                    <span className="acc-detail-label">Department</span>
                                    <span className="acc-detail-value">{profile.department || "Not set"}</span>
                                </div>
                            </div>
                            <div className="acc-profile-detail">
                                <LuGlobe className="acc-text-muted" size={18} />
                                <div>
                                    <span className="acc-detail-label">Website</span>
                                    <span className="acc-detail-value">{profile.website || "Not set"}</span>
                                </div>
                            </div>
                            <div className="acc-profile-detail">
                                <LuPhone className="acc-text-muted" size={18} />
                                <div>
                                    <span className="acc-detail-label">Secondary Phone</span>
                                    <span className="acc-detail-value">{profile.secondary_phone || "Not set"}</span>
                                </div>
                            </div>

                            <div className="acc-profile-detail acc-col-span-2">
                                <LuPencil className="acc-text-muted" size={18} />
                                <div>
                                    <span className="acc-detail-label">Bio</span>
                                    <span className="acc-detail-value">{profile.bio || "No bio written yet."}</span>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            </div>

            <AvatarRemoveDialog
                isOpen={showRemoveAvatar}
                onConfirm={handleRemoveAvatar}
                onCancel={() => setShowRemoveAvatar(false)}
                isLoading={isUploadingAvatar}
            />
        </div>
    );
};

export default ProfileView;