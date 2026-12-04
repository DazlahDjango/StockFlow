import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { useSessions } from "@/hooks/accounts/useSessions";
import { useMfa } from "@/hooks/accounts/useMfa";
import { useApiKeys } from "@/hooks/accounts/useApiKeys";
import { SessionList } from "@/components/accounts/sessions";
import { MfaDeviceList } from "@/components/accounts/mfa";
import { ApiKeyList } from "@/components/accounts/apiKeys";

type Tab = "sessions" | "mfa" | "api-keys";

const SecurityPage: React.FC = () => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();
    const [activeTab, setActiveTab] = useState<Tab>("sessions");

    // Hooks
    const { sessions, loading: loadingSessions, listSessions } = useSessions();
    const { devices, loading: loadingMfa, listDevices } = useMfa();
    const { apiKeys, loading: loadingKeys, listApiKeys } = useApiKeys();

    useEffect(() => {
        if (activeTab === "sessions") listSessions(tenantSlug);
        if (activeTab === "mfa") listDevices(tenantSlug);
        if (activeTab === "api-keys") listApiKeys(tenantSlug);
    }, [activeTab, tenantSlug, listSessions, listDevices, listApiKeys]);

    return (
        <div className="acc-page-container">
            <div className="acc-page-header">
                <div>
                    <h1 className="acc-page-title">Security</h1>
                    <p className="acc-page-subtitle">Manage your active sessions, two-factor authentication, and API keys.</p>
                </div>
            </div>

            <div className="acc-tabs-nav mb-6">
                <button className={`acc-tab-btn ${activeTab === "sessions" ? "acc-tab-btn-active" : ""}`} onClick={() => setActiveTab("sessions")}>Sessions</button>
                <button className={`acc-tab-btn ${activeTab === "mfa" ? "acc-tab-btn-active" : ""}`} onClick={() => setActiveTab("mfa")}>Two-Factor Auth</button>
                <button className={`acc-tab-btn ${activeTab === "api-keys" ? "acc-tab-btn-active" : ""}`} onClick={() => setActiveTab("api-keys")}>API Keys</button>
            </div>

            {activeTab === "sessions" && (
                <SessionList
                    sessions={sessions}
                    loading={loadingSessions}
                    onRevokeClick={(_s) => { /* open dialog */ }}
                    search="" onSearchChange={() => { }} statusFilter="" onStatusFilterChange={() => { }} onClearFilters={() => { }}
                />
            )}

            {activeTab === "mfa" && (
                <MfaDeviceList
                    devices={devices}
                    loading={loadingMfa}
                    onRemoveClick={(_d) => { /* open dialog */ }}
                />
            )}

            {activeTab === "api-keys" && (
                <ApiKeyList
                    apiKeys={apiKeys}
                    loading={loadingKeys}
                    onRevokeClick={(_k) => { /* open dialog */ }}
                    onCreateClick={() => { /* open modal */ }}
                />
            )}
        </div>
    );
};

export default SecurityPage;