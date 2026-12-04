import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { LuEye, LuEyeOff, LuLoader } from "react-icons/lu";
import { LoginLayout } from "./LoginLayout";
import type { PasswordResetConfirmPayload } from "@/types/accounts";

interface ResetPasswordFormProps {
    onSubmit: (data: PasswordResetConfirmPayload) => Promise<void>;
    isLoading?: boolean;
    serverError?: string | null;
    token: string;
}

export const ResetPasswordForm: React.FC<ResetPasswordFormProps> = ({ onSubmit, isLoading, serverError, token }) => {
    const [showPassword, setShowPassword] = useState(false);
    const { register, handleSubmit, watch, formState: { errors } } = useForm<PasswordResetConfirmPayload>({
        defaultValues: { token }
    });

    const newPassword = watch("new_password");

    return (
        <LoginLayout title="Set new password" subtitle="Your new password must be different from previous ones">
            <form onSubmit={handleSubmit(onSubmit)} className="acc-auth-form">
                {serverError && <div className="acc-auth-error-banner">{serverError}</div>}

                <div className="acc-form-group">
                    <label>New Password</label>
                    <div className="acc-input-wrapper">
                        <input
                            type={showPassword ? "text" : "password"}
                            {...register("new_password", { required: "Password is required", minLength: { value: 12, message: "Must be at least 12 characters" } })}
                            className={`acc-input ${errors.new_password ? "acc-input-error" : ""}`}
                        />
                        <button type="button" className="acc-password-toggle" onClick={() => setShowPassword(!showPassword)}>
                            {showPassword ? <LuEyeOff size={18} /> : <LuEye size={18} />}
                        </button>
                    </div>
                    {errors.new_password && <span className="acc-error-text">{errors.new_password.message}</span>}
                </div>

                <div className="acc-form-group">
                    <label>Confirm Password</label>
                    <input
                        type="password"
                        {...register("confirm_password", {
                            required: "Please confirm your password",
                            validate: value => value === newPassword || "Passwords do not match"
                        })}
                        className={`acc-input ${errors.confirm_password ? "acc-input-error" : ""}`}
                    />
                    {errors.confirm_password && <span className="acc-error-text">{errors.confirm_password.message}</span>}
                </div>

                <button type="submit" disabled={isLoading} className="acc-btn-primary">
                    {isLoading ? <><LuLoader className="acc-spin" /> Resetting...</> : "Reset password"}
                </button>
            </form>
        </LoginLayout>
    );
};

export default ResetPasswordForm;