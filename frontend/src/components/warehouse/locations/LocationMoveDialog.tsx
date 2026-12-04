import { useState } from "react";
import { X } from "lucide-react";
import { useLocation, useLocationTree } from "@/hooks/warehouse/useLocations";
import type { Location } from "@/types/warehouse";

interface LocationMoveDialogProps {
    isOpen: boolean;
    slug: string;
    warehouseId: number | string;
    location: Location | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const LocationMoveDialog = ({ isOpen, slug, warehouseId, location, onClose, onSuccess }: LocationMoveDialogProps) => {
    const { move, submitting } = useLocation(slug, warehouseId, location?.id);
    const { data: treeData } = useLocationTree(slug, warehouseId);
    const [newParentId, setNewParentId] = useState<number | null>(location?.parent_id || null);

    if (!isOpen || !location) return null;

    const handleMove = async () => {
        try {
            await move(newParentId);
            onSuccess();
        } catch (err) { }
    };

    // Flattens tree for select dropdown
    const flattenTree = (nodes: any[], depth = 0): any[] => {
        let result: any[] = [];
        nodes.forEach(node => {
            if (node.id !== location.id) { // Prevent moving to self
                result.push({ ...node, displayDepth: depth });
                if (node.children) result = result.concat(flattenTree(node.children, depth + 1));
            }
        });
        return result;
    };

    const options = flattenTree(treeData || []);

    return (
        <div className="war-dialog-overlay">
            <div className="war-dialog">
                <div className="war-dialog-header">
                    <h3 className="war-dialog-title">Move Location: {location.name}</h3>
                    <button className="war-icon-btn" onClick={onClose}><X size={16} /></button>
                </div>
                <div className="war-dialog-body">
                    <div className="war-input-group">
                        <label className="war-label">New Parent Location</label>
                        <select className="war-select full-width" value={newParentId || ""} onChange={(e) => setNewParentId(e.target.value ? Number(e.target.value) : null)}>
                            <option value="">Root Level (No Parent)</option>
                            {options.map(opt => (
                                <option key={opt.id} value={opt.id}>
                                    {"\u00A0".repeat(opt.displayDepth * 4)} {opt.name} ({opt.code})
                                </option>
                            ))}
                        </select>
                    </div>
                </div>
                <div className="war-dialog-footer">
                    <button className="war-btn-secondary" onClick={onClose}>Cancel</button>
                    <button className="war-btn-primary" onClick={handleMove} disabled={submitting}>{submitting ? "Moving..." : "Move Location"}</button>
                </div>
            </div>
        </div>
    );
};

export default LocationMoveDialog;