import { useState } from "react";
import { PageHeader } from "@/components/tenants/common/PageHeader";
import { RequirePermission } from "@/components/tenants/common/RequirePermission";
import { TenantSettingsForm } from "@/components/tenants/settings/TenantSettingsForm";
import { ResetSettingsDialog } from "@/components/tenants/settings/ResetSettingsDialog";

export const TenantSettingsPage = () => {
    const [resetOpen, setResetOpen] = useState(false);
    return (
        <>
            <PageHeader
                title="Settings"
                description="Stock rules, defaults, and locale for this workspace."
                actions={<RequirePermission permission="settings.manage"><button type="button" className="sf-button sf-button--danger" onClick={() => setResetOpen(true)}>Reset settings</button></RequirePermission>}
            />
            <TenantSettingsForm />
            <ResetSettingsDialog open={resetOpen} onClose={() => setResetOpen(false)} />
        </>
    );
};