import React from "react";
import { useForm } from "react-hook-form";
import { LuLoader, LuMail } from "react-icons/lu";
import type { InvitationSendPayload, Role } from "@/types/accounts";

interface UserInviteFormProps {
    onSubmit: (data: InvitationSendPayload) => Promise<void>;
    isLoading?: boolean;
    onCancel: () => void;
    roles: Role[];
}

const UserInviteForm: React.FC<UserInviteFormProps> = ({ onSubmit, isLoading, onCancel, roles }) => {
    const { register, handleSubmit, formState: { errors } } = useForm<InvitationSendPayload>();

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="acc-settings-form">
            <div className="acc-auth-icon-center">
                <LuMail size={48} className="acc-text-primary" />
            </div>
            <p className="acc-text-center acc-text-secondary acc-mb-4">
                Send an invitation email to join this workspace.
            </p>

            <div className="acc-form-group">
                <label>Email Address</label>
                <input type="email" {...register("email", { required: "Email is required" })} className="acc-input" />
                {errors.email && <span className="acc-error-text">{errors.email.message}</span>}
            </div>

            <div className="acc-form-group">
                <label>Assign Role (Optional)</label>
                <select {...register("role_id")} className="acc-input acc-select">
                    <option value="">Default Role</option>
                    {roles.map(role => (
                        <option key={role.id} value={role.id}>{role.name}</option>
                    ))}
                </select>
            </div>

            <div className="acc-form-actions">
                <button type="button" className="acc-btn-secondary" onClick={onCancel} disabled={isLoading}>
                    Cancel
                </button>
                <button type="submit" className="acc-btn-primary" disabled={isLoading}>
                    {isLoading ? <><LuLoader className="acc-spin" /> Sending...</> : "Send Invitation"}
                </button>
            </div>
        </form>
    );
};

export default UserInviteForm;