import { useCallback, useState } from "react";
import { useTenant, useTenantSettings } from "@/hooks/tenants";
import type { ResetSettingsDto } from "@/types/tenants";
import { ConfirmDialog } from "../common/ConfirmDialog";

type ResetSettingsDialogProps = {
    open: boolean;
    fields?: ResetSettingsDto["fields"];
    onClose: () => void;
};

const describe = (fields: ResetSettingsDto["fields"]): string => {
    if (!fields || fields.length === 0) return "All tenant settings will be reset to their defaults.";
    const joined = fields.map((field) => field.replace(/_/g, " ")).join(", ");
    return `The following settings will be reset to defaults: ${joined}.`;
};

export const ResetSettingsDialog = ({ open, fields, onClose }: ResetSettingsDialogProps) => {
    const { data: tenantData } = useTenant();
    const { actions } = useTenantSettings();
    const [submitting, setSubmitting] = useState(false);
    const slug = tenantData.current?.slug ?? "";

    const close = useCallback(() => { if (!submitting) onClose(); }, [submitting, onClose]);

    const confirm = useCallback(async () => {
        if (!slug) return;
        setSubmitting(true);
        try {
            const payload: ResetSettingsDto = fields ? { fields } : {};
            await actions.reset(slug, payload);
            onClose();
        } finally {
            setSubmitting(false);
        }
    }, [actions, fields, onClose, slug]);

    return (
        <ConfirmDialog
            open={open}
            title="Reset tenant settings?"
            description={describe(fields)}
            confirmLabel="Reset settings"
            variant="danger"
            isSubmitting={submitting}
            onCancel={close}
            onConfirm={() => { confirm().catch(() => undefined); }}
        />
    );
};