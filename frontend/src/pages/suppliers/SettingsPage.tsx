// frontend/src/pages/suppliers/SettingsPage.tsx

import { useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierSettings } from "@/hooks/suppliers";
import { SettingsView, SettingsResetDialog } from "@/components/suppliers/settings";
import { SupplierBreadcrumbs } from "@/components/suppliers/common";
import { LuRefreshCcw } from "react-icons/lu";

const SettingsPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { items, loading, setValue, resetAll } = useSupplierSettings(tenantSlug);
    const [isResetOpen, setIsResetOpen] = useState(false);

    return (
        <div className="sup-page">
            <SupplierBreadcrumbs items={[
                { label: "Suppliers", path: "/suppliers" },
                { label: "Settings" }
            ]} />
            <div className="sup-page__header">
                <div>
                    <h1 className="sup-page__title">Supplier Settings</h1>
                    <p className="sup-page__desc">Configure global policies for how suppliers are managed.</p>
                </div>
                <button type="button" className="sup-btn sup-btn--secondary" onClick={() => setIsResetOpen(true)}>
                    <LuRefreshCcw size={16} /> Reset to Defaults
                </button>
            </div>

            {!loading && (
                <SettingsView
                    settings={items}
                    onUpdateValue={(key, value, isEnabled) => setValue(key, { value, is_enabled: isEnabled })}
                />
            )}

            <SettingsResetDialog
                isOpen={isResetOpen}
                onClose={() => setIsResetOpen(false)}
                onConfirm={async () => {
                    await resetAll();
                    setIsResetOpen(false);
                }}
            />
        </div>
    );
};

export default SettingsPage;