import React, { useState } from "react";
import { useNavigate, useParams, useLocation } from "react-router-dom";
import { useAuth } from "@/hooks/accounts";
import { LoginForm } from "@/components/accounts/auth";
import { LoginLayout } from "@/components/accounts/auth/LoginLayout";
import { MfaVerifyForm } from "@/components/accounts/auth/MfaVerifyForm";
import { ApiError } from "@/services/accounts";
import type { LoginPayload } from "@/types/accounts";

// Helper to safely extract the error message from Redux state
const getErrorMessage = (err: unknown): string | null => {
    if (err instanceof ApiError) return err.message;
    if (err && typeof err === "object" && "message" in err) return String((err as { message: string }).message);
    return null;
};

const LoginPage: React.FC = () => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();
    const navigate = useNavigate();
    const location = useLocation();

    const { login, verifyMfa, isMfaPending, error, submitting } = useAuth();
    const [mfaToken, setMfaToken] = useState<string | null>(null);

    const from = (location.state as { from?: { pathname: string } })?.from?.pathname || `/t/${tenantSlug}/dashboard`;
    const errorMessage = getErrorMessage(error);

    const handleLogin = async (data: LoginPayload) => {
        try {
            const res = await login(tenantSlug, data);
            if (res.mfa_required) {
                setMfaToken(res.mfa_token);
            } else {
                navigate(from, { replace: true });
            }
        } catch {
            // Handled by Redux `error` state
        }
    };

    const handleMfaVerify = async (code: string) => {
        if (!mfaToken) return;
        try {
            await verifyMfa(tenantSlug, { mfa_token: mfaToken, code });
            navigate(from, { replace: true });
        } catch {
            // Handled by Redux `error` state
        }
    };

    if (isMfaPending && mfaToken) {
        return (
            <LoginLayout title="Two-factor authentication" subtitle="Enter the code from your authenticator app">
                <MfaVerifyForm
                    onSubmit={(data) => handleMfaVerify(data.code)}
                    isLoading={submitting}
                    serverError={errorMessage}
                    mfaToken={mfaToken}
                />
            </LoginLayout>
        );
    }

    return (
        <LoginForm
            onSubmit={handleLogin}
            isLoading={submitting}
            serverError={errorMessage}
            tenantSlug={tenantSlug}
        />
    );
};

export default LoginPage;