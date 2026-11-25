import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { LuCircleHelp, LuX, LuCheck } from "react-icons/lu";
import { useInvitations } from "@/hooks/tenants";
import type { TenantMembership } from "@/types/tenants";
import { EmptyState } from "../common/EmptyState";

type AcceptInvitePageProps = {
    isAuthenticated: boolean;
    onRequireLogin: (token: string) => void;
    onAccepted: (membership: TenantMembership) => void;
    onDeclined: () => void;
};

type Stage = "idle" | "accepting" | "declining" | "accepted" | "declined" | "error";

export const AcceptInvitePage = ({ isAuthenticated, onRequireLogin, onAccepted, onDeclined }: AcceptInvitePageProps) => {
    const [params] = useSearchParams();
    const { actions } = useInvitations();
    const [stage, setStage] = useState<Stage>("idle");
    const [error, setError] = useState<string | null>(null);
    const token = useMemo(() => params.get("token") ?? "", [params]);

    useEffect(() => {
        if (!isAuthenticated && token) {
            onRequireLogin(token);
        }
    }, [isAuthenticated, onRequireLogin, token]);

    const accept = useCallback(async () => {
        if (!token) return;
        setStage("accepting");
        setError(null);
        try {
            const membership = await actions.accept({ token });
            setStage("accepted");
            onAccepted(membership);
        } catch {
            setStage("error");
            setError("This invitation could not be accepted. It may be expired or already used.");
        }
    }, [actions, onAccepted, token]);

    const decline = useCallback(async () => {
        if (!token) return;
        setStage("declining");
        setError(null);
        try {
            await actions.decline({ token });
            setStage("declined");
            onDeclined();
        } catch {
            setStage("error");
            setError("This invitation could not be declined.");
        }
    }, [actions, onDeclined, token]);

    if (!token) {
        return <EmptyState icon={<LuCircleHelp size={24} />} title="Invitation token missing" description="This link is incomplete. Ask your workspace administrator for a new invitation." />;
    }

    if (!isAuthenticated) {
        return <EmptyState icon={<LuCircleHelp size={24} />} title="Sign in required" description="Sign in or create an account to accept this invitation." />;
    }

    if (stage === "accepted") {
        return <EmptyState icon={<LuCheck size={24} />} title="Invitation accepted" description="You now have access to this workspace." />;
    }

    if (stage === "declined") {
        return <EmptyState icon={<LuX size={24} />} title="Invitation declined" description="You have declined this invitation." />;
    }

    const busy = stage === "accepting" || stage === "declining";

    return (
        <div className="sf-panel sf-panel--narrow">
            <h1 className="sf-page-header__title">Workspace invitation</h1>
            <p className="sf-panel__meta">You have been invited to join a workspace. Accepting will add you as a member with the role assigned by the inviter.</p>
            {error ? <p className="sf-field__error">{error}</p> : null}
            <div className="sf-action-row">
                <button type="button" className="sf-button sf-button--primary" onClick={() => { accept().catch(() => undefined); }} disabled={busy}>{stage === "accepting" ? "Accepting..." : "Accept invitation"}</button>
                <button type="button" className="sf-button sf-button--secondary" onClick={() => { decline().catch(() => undefined); }} disabled={busy}>{stage === "declining" ? "Declining..." : "Decline"}</button>
            </div>
        </div>
    );
};