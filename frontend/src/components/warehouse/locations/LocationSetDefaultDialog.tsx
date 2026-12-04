import { useState } from "react";
import { X } from "lucide-react";
import { useLocation } from "@/hooks/warehouse/useLocations";
import type { Location } from "@/types/warehouse";

interface LocationSetDefaultDialogProps {
    isOpen: boolean;
    slug: string;
    warehouseId: number | string;
    location: Location | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const LocationSetDefaultDialog = ({ isOpen, slug, warehouseId, location, onClose, onSuccess }: LocationSetDefaultDialogProps) => {
    const { setDefault, submitting } = useLocation(slug, warehouseId, location?.id);

    if (!isOpen || !location) return null;

    const flags = [
        { key: "is_default_receiving", label: "Default Receiving", current: location.is_default_receiving },
        { key: "is_default_dispatch", label: "Default Dispatch", current: location.is_default_dispatch },
        { key: "is_default_returns", label: "Default Returns", current: location.is_default_returns },
        { key: "is_default_quarantine", label: "Default Quarantine", current: location.is_default_quarantine },
    ];

    const handleToggle = async (flagKey: string, currentValue: boolean) => {
        try {
            await setDefault(flagKey, !currentValue);
            onSuccess();
        } catch (err) { }
    };

    return (
        <div className="war-dialog-overlay">
            <div className="war-dialog">
                <div className="war-dialog-header">
                    <h3 className="war-dialog-title">Default Roles: {location.name}</h3>
                    <button className="war-icon-btn" onClick={onClose}><X size={16} /></button>
                </div>
                <div className="war-dialog-body">
                    <p className="war-text-secondary mb-4">Toggle which roles this location fulfills by default during stock movements.</p>
                    <div className="war-flex-col gap-3">
                        {flags.map(flag => (
                            <div key={flag.key} className="war-toggle-row">
                                <span>{flag.label}</span>
                                <button className={`war-switch ${flag.current ? "active" : ""}`} onClick={() => handleToggle(flag.key, flag.current)} disabled={submitting}>
                                    <div className="war-switch-thumb" />
                                </button>
                            </div>
                        ))}
                    </div>
                </div>
                <div className="war-dialog-footer">
                    <button className="war-btn-secondary" onClick={onClose}>Close</button>
                </div>
            </div>
        </div>
    );
};

export default LocationSetDefaultDialog;