import { useState } from "react";
import { X, Play, Pause, Archive, RotateCcw, CheckCircle, Star, AlertTriangle } from "lucide-react";
import { useWarehouse } from "@/hooks/warehouse/useWarehouses";
import type { Warehouse } from "@/types/warehouse";

interface WarehouseLifecycleDialogProps {
    isOpen: boolean;
    slug: string;
    warehouse: Warehouse | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const WarehouseLifecycleDialog = ({ isOpen, slug, warehouse, onClose, onSuccess }: WarehouseLifecycleDialogProps) => {
    const { activate, deactivate, suspend, resume, archive, restore, setDefault, submitting } = useWarehouse(slug, warehouse?.id);
    const [reason, setReason] = useState("");

    if (!isOpen || !warehouse) return null;

    const handleAction = async (actionFn: (...args: any[]) => Promise<any>) => {
        try {
            await actionFn(reason);
            onSuccess();
            setReason("");
        } catch (err) { }
    };

    return (
        <div className="war-dialog-overlay">
            <div className="war-dialog">
                <div className="war-dialog-header">
                    <h3 className="war-dialog-title">Manage Lifecycle: {warehouse.name}</h3>
                    <button className="war-icon-btn" onClick={onClose}><X size={16} /></button>
                </div>
                <div className="war-dialog-body">
                    <p className="war-text-secondary" style={{ marginBottom: 16 }}>Current Status: <strong>{warehouse.status.toUpperCase()}</strong></p>

                    <div className="war-lifecycle-actions">
                        {warehouse.status === "draft" && (
                            <button className="war-btn-primary full-width" onClick={() => handleAction(activate)} disabled={submitting}><Play size={16} /> Activate Warehouse</button>
                        )}
                        {warehouse.status === "active" && (
                            <>
                                <button className="war-btn-secondary full-width" onClick={() => handleAction(deactivate)} disabled={submitting}><Pause size={16} /> Deactivate</button>
                                <button className="war-btn-warning full-width" onClick={() => handleAction(suspend)} disabled={submitting}><AlertTriangle size={16} /> Suspend Warehouse</button>
                                {!warehouse.is_default && (
                                    <button className="war-btn-secondary full-width" onClick={() => handleAction(setDefault)} disabled={submitting}><Star size={16} /> Set as Default</button>
                                )}
                            </>
                        )}
                        {warehouse.status === "inactive" && (
                            <button className="war-btn-primary full-width" onClick={() => handleAction(activate)} disabled={submitting}><Play size={16} /> Reactivate</button>
                        )}
                        {warehouse.status === "suspended" && (
                            <button className="war-btn-primary full-width" onClick={() => handleAction(resume)} disabled={submitting}><CheckCircle size={16} /> Resume Operations</button>
                        )}
                        {warehouse.status !== "archived" && (
                            <div className="war-input-group mt-4">
                                <label className="war-label">Reason (Optional for Archive)</label>
                                <input className="war-input" value={reason} onChange={(e) => setReason(e.target.value)} placeholder="e.g., End of lease" />
                                <button className="war-btn-danger full-width mt-2" onClick={() => handleAction(archive)} disabled={submitting}><Archive size={16} /> Archive Warehouse</button>
                            </div>
                        )}
                        {warehouse.status === "archived" && (
                            <button className="war-btn-secondary full-width" onClick={() => handleAction(restore)} disabled={submitting}><RotateCcw size={16} /> Restore to Draft</button>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default WarehouseLifecycleDialog;