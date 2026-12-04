import React from "react";
import { LuMail, LuLoader } from "react-icons/lu";
import { LoginLayout } from "./LoginLayout";

interface VerifyEmailNoticeProps {
    email: string;
    onResend: () => Promise<void>;
    isResending?: boolean;
}

export const VerifyEmailNotice: React.FC<VerifyEmailNoticeProps> = ({ email, onResend, isResending }) => {
    return (
        <LoginLayout title="Check your email" subtitle="We've sent you a verification link">
            <div className="acc-auth-notice">
                <div className="acc-auth-icon-wrapper">
                    <LuMail size={48} className="acc-text-primary" />
                </div>
                <p className="acc-auth-notice-text">
                    We sent a verification link to <strong>{email}</strong>. Click the link in the email to activate your account.
                </p>
                <p className="acc-auth-muted-text">Didn't receive the email?</p>
                <button onClick={onResend} disabled={isResending} className="acc-btn-secondary">
                    {isResending ? <><LuLoader className="acc-spin" /> Resending...</> : "Resend verification email"}
                </button>
            </div>
        </LoginLayout>
    );
};

export default VerifyEmailNotice;