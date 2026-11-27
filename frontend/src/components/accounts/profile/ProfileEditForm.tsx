import React from "react";
import { useForm } from "react-hook-form";
import { LuLoader } from "react-icons/lu";
import type { UserProfile, UserProfileUpdatePayload } from "@/types/accounts";

interface ProfileEditFormProps {
    profile: UserProfile;
    onSubmit: (data: UserProfileUpdatePayload) => Promise<void>;
    isLoading?: boolean;
    onCancel: () => void;
}

const ProfileEditForm: React.FC<ProfileEditFormProps> = ({ profile, onSubmit, isLoading, onCancel }) => {
    const { register, handleSubmit, formState: { errors } } = useForm<UserProfileUpdatePayload>({
        defaultValues: {
            display_name: profile.display_name,
            job_title: profile.job_title,
            department: profile.department,
            company_name: profile.company_name,
            website: profile.website,
            bio: profile.bio,
            secondary_phone: profile.secondary_phone,
        }
    });

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="acc-settings-form">
            <div className="acc-form-row">
                <div className="acc-form-group">
                    <label>Display Name</label>
                    <input type="text" {...register("display_name")} className="acc-input" placeholder="How your name appears" />
                </div>
                <div className="acc-form-group">
                    <label>Job Title</label>
                    <input type="text" {...register("job_title")} className="acc-input" placeholder="e.g. Warehouse Manager" />
                </div>
            </div>

            <div className="acc-form-row">
                <div className="acc-form-group">
                    <label>Department</label>
                    <input type="text" {...register("department")} className="acc-input" />
                </div>
                <div className="acc-form-group">
                    <label>Company</label>
                    <input type="text" {...register("company_name")} className="acc-input" />
                </div>
            </div>

            <div className="acc-form-group">
                <label>Website</label>
                <input type="url" {...register("website")} className="acc-input" placeholder="https://" />
            </div>

            <div className="acc-form-group">
                <label>Secondary Phone</label>
                <input type="tel" {...register("secondary_phone")} className="acc-input" />
            </div>

            <div className="acc-form-group">
                <label>Bio</label>
                <textarea {...register("bio")} className="acc-input" rows={4} placeholder="Tell us a little about yourself" />
            </div>

            <div className="acc-form-actions">
                <button type="button" className="acc-btn-secondary" onClick={onCancel} disabled={isLoading}>
                    Cancel
                </button>
                <button type="submit" className="acc-btn-primary" disabled={isLoading}>
                    {isLoading ? <><LuLoader className="acc-spin" /> Saving...</> : "Save Changes"}
                </button>
            </div>
        </form>
    );
};

export default ProfileEditForm;