import React from "react";
import { useForm } from "react-hook-form";
import { Link } from "react-router-dom";
import { LuLoader, LuArrowLeft } from "react-icons/lu";
import { LoginLayout } from "./LoginLayout";
import type { PasswordResetRequestPayload } from "@/types/accounts";

interface ForgotPasswordFormProps {
    onSubmit: (data: PasswordResetRequestPayload) => Promise<void>;
    isLoading?: boolean;
    successMessage?: string | null;
    tenantSlug: string;
}

export const ForgotPasswordForm: React.FC<ForgotPasswordFormProps> = ({ onSubmit, isLoading, successMessage, tenantSlug }) => {
    const { register, handleSubmit, formState: { errors } } = useForm<PasswordResetRequestPayload>();

    return (
        <LoginLayout title="Reset password" subtitle="We'll send you a link to reset your password">
            {successMessage ? (
                <div className="acc-auth-success-banner">
                    {successMessage}
                </div>
            ) : (
                <form onSubmit={handleSubmit(onSubmit)} className="acc-auth-form">
                    <div className="acc-form-group">
                        <label>Email address</label>
                        <input type="email" {...register("email", { required: "Email is required" })} className="acc-input" placeholder="you@company.com" />
                        {errors.email && <span className="acc-error-text">{errors.email.message}</span>}
                    </div>

                    <button type="submit" disabled={isLoading} className="acc-btn-primary">
                        {isLoading ? <><LuLoader className="acc-spin" /> Sending...</> : "Send reset link"}
                    </button>
                </form>
            )}

            <div className="acc-auth-back-link">
                <Link to={`/t/${tenantSlug}/accounts/login`} className="acc-link inline-flex items-center gap-2">
                    <LuArrowLeft size={16} /> Back to sign in
                </Link>
            </div>
        </LoginLayout>
    );
};

export default ForgotPasswordForm;