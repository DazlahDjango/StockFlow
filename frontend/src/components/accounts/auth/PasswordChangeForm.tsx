import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { LuEye, LuEyeOff, LuLoader } from "react-icons/lu";
import type { PasswordChangePayload } from "@/types/accounts";

interface PasswordChangeFormProps {
    onSubmit: (data: PasswordChangePayload) => Promise<void>;
    isLoading?: boolean;
    serverError?: string | null;
}

export const PasswordChangeForm: React.FC<PasswordChangeFormProps> = ({ onSubmit, isLoading, serverError }) => {
    const [showCurrent, setShowCurrent] = useState(false);
    const [showNew, setShowNew] = useState(false);
    const { register, handleSubmit, watch, reset, formState: { errors } } = useForm<PasswordChangePayload>();

    const newPassword = watch("new_password");

    const submitHandler = async (data: PasswordChangePayload) => {
        await onSubmit(data);
        reset();
    };

    return (
        <form onSubmit={handleSubmit(submitHandler)} className="acc-settings-form">
            {serverError && <div className="acc-auth-error-banner">{serverError}</div>}

            <div className="acc-form-group">
                <label>Current Password</label>
                <div className="acc-input-wrapper">
                    <input
                        type={showCurrent ? "text" : "password"}
                        {...register("current_password", { required: "Current password is required" })}
                        className={`acc-input ${errors.current_password ? "acc-input-error" : ""}`}
                    />
                    <button type="button" className="acc-password-toggle" onClick={() => setShowCurrent(!showCurrent)}>
                        {showCurrent ? <LuEyeOff size={18} /> : <LuEye size={18} />}
                    </button>
                </div>
                {errors.current_password && <span className="acc-error-text">{errors.current_password.message}</span>}
            </div>

            <div className="acc-form-group">
                <label>New Password</label>
                <div className="acc-input-wrapper">
                    <input
                        type={showNew ? "text" : "password"}
                        {...register("new_password", { required: "New password is required", minLength: { value: 12, message: "Must be at least 12 characters" } })}
                        className={`acc-input ${errors.new_password ? "acc-input-error" : ""}`}
                    />
                    <button type="button" className="acc-password-toggle" onClick={() => setShowNew(!showNew)}>
                        {showNew ? <LuEyeOff size={18} /> : <LuEye size={18} />}
                    </button>
                </div>
                {errors.new_password && <span className="acc-error-text">{errors.new_password.message}</span>}
            </div>

            <div className="acc-form-group">
                <label>Confirm New Password</label>
                <input
                    type="password"
                    {...register("confirm_password", {
                        required: "Please confirm your new password",
                        validate: value => value === newPassword || "Passwords do not match"
                    })}
                    className={`acc-input ${errors.confirm_password ? "acc-input-error" : ""}`}
                />
                {errors.confirm_password && <span className="acc-error-text">{errors.confirm_password.message}</span>}
            </div>

            <button type="submit" disabled={isLoading} className="acc-btn-primary">
                {isLoading ? <><LuLoader className="acc-spin" /> Updating...</> : "Update password"}
            </button>
        </form>
    );
};

export default PasswordChangeForm;