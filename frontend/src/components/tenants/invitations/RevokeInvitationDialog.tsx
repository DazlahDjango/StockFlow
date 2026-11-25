import { useCallback, useState } from "react";
import { useInvitations, useTenant } from "@/hooks/tenants";
import type { TenantInvitation } from "@/types/tenants";
import { ConfirmDialog } from "../common/ConfirmDialog";

type RevokeInvitationDialogProps = {
    open: boolean;
    invitation: TenantInvitation | null;
    onClose: () => void;
};

export const RevokeInvitationDialog = ({ open, invitation, onClose }: RevokeInvitationDialogProps) => {
    const { data: tenantData } = useTenant();
    const { actions } = useInvitations();
    const [submitting, setSubmitting] = useState(false);
    const slug = tenantData.current?.slug ?? "";

    const close = useCallback(() => { if (!submitting) onClose(); }, [submitting, onClose]);

    const confirm = useCallback(async () => {
        if (!slug || !invitation) return;
        setSubmitting(true);
        try {
            await actions.revoke(slug, invitation.id);
            onClose();
        } finally {
            setSubmitting(false);
        }
    }, [actions, invitation, onClose, slug]);

    if (!invitation) return null;

    return (
        <ConfirmDialog
            open={open}
            title={`Revoke invitation for ${invitation.email}?`}
            description="The recipient will no longer be able to use this invitation. This cannot be undone from the UI."
            confirmLabel="Revoke invitation"
            variant="danger"
            isSubmitting={submitting}
            onCancel={close}
            onConfirm={() => { confirm().catch(() => undefined); }}
        />
    );
};