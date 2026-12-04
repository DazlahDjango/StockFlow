import React from "react";
import { useForm } from "react-hook-form";
import { LuLoader, LuShieldCheck } from "react-icons/lu";
import { LoginLayout } from "./LoginLayout";
import type { MfaVerifyPayload } from "@/types/accounts";

interface MfaVerifyFormProps {
    onSubmit: (data: MfaVerifyPayload) => Promise<void>;
    isLoading?: boolean;
    serverError?: string | null;
    mfaToken: string;
}

export const MfaVerifyForm: React.FC<MfaVerifyFormProps> = ({ onSubmit, isLoading, serverError, mfaToken }) => {
    const { register, handleSubmit, formState: { errors } } = useForm<MfaVerifyPayload>({
        defaultValues: { mfa_token: mfaToken }
    });

    return (
        <LoginLayout title="Two-factor authentication" subtitle="Enter the code from your authenticator app">
            <form onSubmit={handleSubmit(onSubmit)} className="acc-auth-form">
                {serverError && <div className="acc-auth-error-banner">{serverError}</div>}

                <div className="acc-auth-icon-center">
                    <LuShieldCheck size={48} className="acc-text-primary" />
                </div>

                <div className="acc-form-group">
                    <label className="acc-center-label">Authentication Code</label>
                    <input
                        type="text"
                        inputMode="numeric"
                        autoComplete="one-time-code"
                        maxLength={6}
                        {...register("code", { required: "Code is required", minLength: { value: 6, message: "Must be 6 digits" } })}
                        className={`acc-input acc-input-code ${errors.code ? "acc-input-error" : ""}`}
                        placeholder="000000"
                    />
                    {errors.code && <span className="acc-error-text acc-text-center">{errors.code.message}</span>}
                </div>

                <button type="submit" disabled={isLoading} className="acc-btn-primary">
                    {isLoading ? <><LuLoader className="acc-spin" /> Verifying...</> : "Verify code"}
                </button>
            </form>
        </LoginLayout>
    );
};

export default MfaVerifyForm;