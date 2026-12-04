import React from "react";
import { useForm } from "react-hook-form";
import { LuShieldAlert, LuLoader } from "react-icons/lu";
import { LoginLayout } from "./LoginLayout";
import type { MFADisablePayload } from "@/types/accounts";

interface MfaDisableFormProps {
    onSubmit: (data: MFADisablePayload) => Promise<void>;
    isLoading?: boolean;
    serverError?: string | null;
}

export const MfaDisableForm: React.FC<MfaDisableFormProps> = ({ onSubmit, isLoading, serverError }) => {
    const { register, handleSubmit, formState: { errors } } = useForm<MFADisablePayload>();

    return (
        <LoginLayout title="Disable two-factor authentication" subtitle="This will make your account less secure">
            <form onSubmit={handleSubmit(onSubmit)} className="acc-auth-form">
                {serverError && <div className="acc-auth-error-banner">{serverError}</div>}

                <div className="acc-auth-icon-center">
                    <LuShieldAlert size={48} className="acc-text-danger" />
                </div>

                <p className="acc-auth-notice-text acc-text-center">
                    Are you sure you want to disable MFA? This will remove the extra security layer from your account.
                </p>

                <div className="acc-form-group">
                    <label>Confirm your password to proceed</label>
                    <input
                        type="password"
                        {...register("password", { required: "Password is required" })}
                        className={`acc-input ${errors.password ? "acc-input-error" : ""}`}
                    />
                    {errors.password && <span className="acc-error-text">{errors.password.message}</span>}
                </div>

                <button type="submit" disabled={isLoading} className="acc-btn-danger">
                    {isLoading ? <><LuLoader className="acc-spin" /> Disabling...</> : "Disable MFA"}
                </button>
            </form>
        </LoginLayout>
    );
};

export default MfaDisableForm;