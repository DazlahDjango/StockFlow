import React from "react";
import { useForm } from "react-hook-form";
import { LuLoader } from "react-icons/lu";
import type { UserUpdatePayload, User } from "@/types/accounts";

interface UserEditFormProps {
    user: User;
    onSubmit: (data: UserUpdatePayload) => Promise<void>;
    isLoading?: boolean;
    onCancel: () => void;
}

const UserEditForm: React.FC<UserEditFormProps> = ({ user, onSubmit, isLoading, onCancel }) => {
    const { register, handleSubmit, formState: { errors } } = useForm<UserUpdatePayload>({
        defaultValues: {
            first_name: user.first_name,
            last_name: user.last_name,
            phone_number: user.phone_number,
            timezone: user.timezone,
            status: user.status,
        }
    });

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="acc-settings-form">
            <div className="acc-form-row">
                <div className="acc-form-group">
                    <label>First Name</label>
                    <input type="text" {...register("first_name", { required: "Required" })} className="acc-input" />
                </div>
                <div className="acc-form-group">
                    <label>Last Name</label>
                    <input type="text" {...register("last_name", { required: "Required" })} className="acc-input" />
                </div>
            </div>

            <div className="acc-form-group">
                <label>Phone Number</label>
                <input type="tel" {...register("phone_number")} className="acc-input" />
            </div>

            <div className="acc-form-group">
                <label>Timezone</label>
                <input type="text" {...register("timezone")} className="acc-input" placeholder="e.g. America/New_York" />
            </div>

            <div className="acc-form-group">
                <label>Account Status</label>
                <select {...register("status")} className="acc-input acc-select">
                    <option value="active">Active</option>
                    <option value="inactive">Inactive</option>
                    <option value="suspended">Suspended</option>
                </select>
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

export default UserEditForm;