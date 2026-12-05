import React, { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { LoginForm } from "@/components/accounts/auth";
import { LoginLayout } from "@/components/accounts/auth/LoginLayout";
import { MfaVerifyForm } from "@/components/accounts/auth/MfaVerifyForm";
import { useAuth } from "@/hooks/accounts";
import { ApiError } from "@/services/accounts";
import type { LoginPayload } from "@/types/accounts";

const getErrorMessage = (error: unknown): string | null => {
    if (error instanceof ApiError) return error.message;
    if (error && typeof error === "object" && "message" in error) {
        return String((error as { message: string }).message);
    }
    return null;
};

const PlatformLoginPage: React.FC = () => {
    const navigate = useNavigate();
    const location = useLocation();
    const { platformLogin, verifyPlatformMfa, isMfaPending, error, submitting } = useAuth();
    const [mfaToken, setMfaToken] = useState<string | null>(null);
    const from = (location.state as { from?: { pathname: string } })?.from?.pathname ?? "/platform";
    const errorMessage = getErrorMessage(error);

    const handleLogin = async (payload: LoginPayload): Promise<void> => {
        try {
            const response = await platformLogin(payload);
            if (response.mfa_required) {
                setMfaToken(response.mfa_token);
            } else {
                navigate(from, { replace: true });
            }
        } catch {
            // The auth slice exposes the request error.
        }
    };

    const handleMfaVerify = async (code: string): Promise<void> => {
        if (!mfaToken) return;
        try {
            await verifyPlatformMfa({ mfa_token: mfaToken, code });
            navigate(from, { replace: true });
        } catch {
            // The auth slice exposes the request error.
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
            platform
        />
    );
};

export default PlatformLoginPage;
