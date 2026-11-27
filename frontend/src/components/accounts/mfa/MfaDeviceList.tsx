import React from "react";
import { LuShieldCheck } from "react-icons/lu";
import type { MFADevice } from "@/types/accounts";
import { EmptyState } from "../common/EmptyState";
import MfaDeviceCard from "./MfaDeviceCard";
import MfaDeviceTable from "./MfaDeviceTable";

interface MfaDeviceListProps {
    devices: MFADevice[];
    loading: boolean;
    viewMode?: "table" | "cards";
    showUserColumn?: boolean;
    onRemoveClick: (device: MFADevice) => void;
    isRemoving?: boolean;
}

const MfaDeviceList: React.FC<MfaDeviceListProps> = ({
    devices,
    loading,
    viewMode = "table",
    showUserColumn = true,
    onRemoveClick,
    isRemoving,
}) => {
    if (loading && devices.length === 0) {
        return (
            <div className="acc-flex-center acc-p-8">
                <div className="acc-spinner" />
                <span className="acc-ml-2 acc-text-secondary">Loading devices...</span>
            </div>
        );
    }

    if (devices.length === 0) {
        return (
            <EmptyState
                icon={<LuShieldCheck size={48} />}
                title="No MFA devices"
                description="This user has not enrolled any MFA devices yet."
            />
        );
    }

    return viewMode === "table" ? (
        <MfaDeviceTable
            devices={devices}
            onRemoveClick={onRemoveClick}
            showUserColumn={showUserColumn}
            isRemoving={isRemoving}
        />
    ) : (
        <div className="acc-mfa-grid">
            {devices.map((device) => (
                <MfaDeviceCard
                    key={device.id}
                    device={device}
                    onRemoveClick={onRemoveClick}
                    isRemoving={isRemoving}
                />
            ))}
        </div>
    );
};

export default MfaDeviceList;