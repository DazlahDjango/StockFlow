import { useCallback } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { AcceptInvitePage } from "@/components/tenants/invitations/AcceptInvitePage";
import type { TenantMembership } from "@/types/tenants";

type AcceptInviteRouteProps = {
    isAuthenticated: boolean;
    loginPath?: string;
};

export const AcceptInviteRoute = ({ isAuthenticated, loginPath = "/login" }: AcceptInviteRouteProps) => {
    const navigate = useNavigate();
    const [params] = useSearchParams();

    const onRequireLogin = useCallback((token: string) => {
        navigate(`${loginPath}?redirect=${encodeURIComponent(`/invitations/accept?token=${token}`)}`, { replace: true });
    }, [loginPath, navigate]);

    const onAccepted = useCallback((membership: TenantMembership) => {
        void membership;
        navigate("/select-tenant", { replace: true, state: { invited: true } });
    }, [navigate]);

    const onDeclined = useCallback(() => {
        navigate("/", { replace: true });
    }, [navigate]);

    const token = params.get("token") ?? "";

    if (!token) {
        navigate("/", { replace: true });
        return null;
    }

    return <AcceptInvitePage isAuthenticated={isAuthenticated} onRequireLogin={onRequireLogin} onAccepted={onAccepted} onDeclined={onDeclined} />;
};