import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useUsers } from "@/hooks/accounts";
import { useSessions } from "@/hooks/accounts";
import { useMfa } from "@/hooks/accounts";
import { UserDetail } from "@/components/accounts/users";
import { SessionList } from "@/components/accounts/sessions";
import { MfaDeviceList } from "@/components/accounts/mfa";

const UserDetailPage: React.FC = () => {
    const { tenantSlug = "default", userId = "" } = useParams<{ tenantSlug: string; userId: string }>();
    const navigate = useNavigate();

    const { selectedUser, getUser } = useUsers();
    const { sessions, listSessions, loading: loadingSessions } = useSessions();
    const { devices, listDevices, loading: loadingMfa } = useMfa();
    const [activeTab, setActiveTab] = useState<"sessions" | "mfa">("sessions");

    useEffect(() => {
        if (userId) {
            getUser(tenantSlug, userId);
            listSessions(tenantSlug, { user: userId });
            listDevices(tenantSlug);
        }
    }, [tenantSlug, userId, getUser, listSessions, listDevices]);

    if (!selectedUser) {
        return <div className="acc-p-8">Loading user...</div>;
    }

    return (
        <div className="acc-page-container">
            <button className="acc-btn-text mb-4" onClick={() => navigate(-1)}>
                &larr; Back to Users
            </button>

            <UserDetail
                user={selectedUser}
                onEdit={() => { /* Open edit modal */ }}
                onResetPassword={() => { /* Open reset dialog */ }}
            />

            <div className="acc-tabs-nav mt-8 mb-4">
                <button className={`acc-tab-btn ${activeTab === "sessions" ? "acc-tab-btn-active" : ""}`} onClick={() => setActiveTab("sessions")}>Sessions</button>
                <button className={`acc-tab-btn ${activeTab === "mfa" ? "acc-tab-btn-active" : ""}`} onClick={() => setActiveTab("mfa")}>MFA Devices</button>
            </div>

            {activeTab === "sessions" && (
                <SessionList
                    sessions={sessions}
                    loading={loadingSessions}
                    onRevokeClick={(_s) => { /* open revoke dialog */ }}
                    search="" onSearchChange={() => { }} statusFilter="" onStatusFilterChange={() => { }} onClearFilters={() => { }}
                />
            )}

            {activeTab === "mfa" && (
                <MfaDeviceList
                    devices={devices}
                    loading={loadingMfa}
                    onRemoveClick={(_d) => { /* open remove dialog */ }}
                />
            )}
        </div>
    );
};

export default UserDetailPage;