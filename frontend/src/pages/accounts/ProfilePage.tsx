import React, { useEffect } from "react";
import { useParams } from "react-router-dom";
import { useProfile } from "@/hooks/accounts/useProfile";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";
import { ProfileView } from "@/components/accounts/profile";
import { toast } from "sonner";

const ProfilePage: React.FC = () => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();
    const { profile, loading, getProfile, updateProfile, uploadAvatar, removeAvatar, submitting } = useProfile();
    const { user } = useCurrentUser();

    useEffect(() => {
        getProfile(tenantSlug);
    }, [tenantSlug, getProfile]);

    if (loading || !profile || !user) {
        return <div className="acc-p-8">Loading profile...</div>;
    }

    return (
        <div className="acc-page-container">
            <ProfileView
                user={user}
                profile={profile}
                onUpdateProfile={async (data) => {
                    await updateProfile(tenantSlug, data);
                    toast.success("Profile updated.");
                }}
                onUploadAvatar={async (file) => {
                    await uploadAvatar(tenantSlug, file);
                    toast.success("Avatar updated.");
                }}
                onRemoveAvatar={async () => {
                    await removeAvatar(tenantSlug);
                    toast.success("Avatar removed.");
                }}
                isUpdating={submitting}
                isUploadingAvatar={submitting}
            />
        </div>
    );
};

export default ProfilePage;