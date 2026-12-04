import React, { useEffect, useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { VerifyEmailNotice } from "@/components/accounts/auth";
import { emailVerificationService } from "@/services/accounts";
import { toast } from "sonner";

const VerifyEmailPage: React.FC = () => {
    const [searchParams] = useSearchParams();
    const navigate = useNavigate();
    const email = searchParams.get("email") || "";
    const token = searchParams.get("token");

    const [isVerifying, setIsVerifying] = useState(false);
    const [isResending, setIsResending] = useState(false);

    // If a token is present in the URL, auto-verify
    useEffect(() => {
        if (token) {
            setIsVerifying(true);
            emailVerificationService.confirm({ token })
                .then(() => {
                    toast.success("Email verified successfully! You can now log in.");
                    navigate("/accounts/login");
                })
                .catch(() => {
                    toast.error("Invalid or expired verification link.");
                })
                .finally(() => setIsVerifying(false));
        }
    }, [token, navigate]);

    const handleResend = async () => {
        setIsResending(true);
        try {
            await emailVerificationService.resend({ email });
            toast.success("Verification email resent.");
        } catch {
            toast.error("Failed to resend email.");
        } finally {
            setIsResending(false);
        }
    };

    if (isVerifying) {
        return <div className="acc-flex-center h-screen">Verifying your email...</div>;
    }

    return (
        <VerifyEmailNotice
            email={email}
            onResend={handleResend}
            isResending={isResending}
        />
    );
};

export default VerifyEmailPage;