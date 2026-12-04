import React from "react";
import { useForm } from "react-hook-form";
import { LuShieldAlert, LuLoader } from "react-icons/lu";
import { LoginLayout } from "./LoginLayout";
import type { MFADisablePayload } from "@/types/accounts";

interface MfaChallengeFormProps {
    onConfirm: (data: MFADisablePayload) => Promise<void>;
    isLoading?: boolean;
    serverError?: string | null;
}

export const MfaChallengeForm: React.FC<MfaChallengeFormProps> = ({ onConfirm, isLoading, serverError }) => {
    const { register, handleSubmit, formState: { errors } } = useForm<MFADisablePayload>();

    return (
        <LoginLayout title="Set up two-factor authentication" subtitle="Protect your account with an extra layer of security">
            <form onSubmit={handleSubmit(onConfirm)} className="acc-auth-form">
                {serverError && <div className="acc-auth-error-banner">{serverError}</div>}

                <div className="acc-auth-icon-center">
                    <LuShieldAlert size={48} className="acc-text-warning" />
                </div>

                <p className="acc-auth-notice-text acc-text-center">
                    To enable two-factor authentication, please confirm your password.
                </p>

                <div className="acc-form-group">
                    <label>Current Password</label>
                    <input
                        type="password"
                        {...register("password", { required: "Password is required" })}
                        className={`acc-input ${errors.password ? "acc-input-error" : ""}`}
                    />
                    {errors.password && <span className="acc-error-text">{errors.password.message}</span>}
                </div>

                <button type="submit" disabled={isLoading} className="acc-btn-primary">
                    {isLoading ? <><LuLoader className="acc-spin" /> Verifying...</> : "Continue"}
                </button>
            </form>
        </LoginLayout>
    );
};

export default MfaChallengeForm;
