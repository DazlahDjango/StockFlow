import { type FC, useState } from "react";
import { useMovements } from "@/hooks/inventory";
import { MOVEMENT_TYPE_OPTIONS, REFERENCE_TYPE_OPTIONS } from "@/constants/custom/inventory";
import type { MovementType, ReferenceType } from "@/types/inventory";
import { v4 as uuidv4 } from "uuid";

interface MovementCreateFormProps {
    tenantSlug: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const MovementCreateForm: FC<MovementCreateFormProps> = ({ tenantSlug, onSuccess, onCancel }) => {
    const { create, mutationLoading, mutationError } = useMovements(tenantSlug);
    const [product, setProduct] = useState("");
    const [warehouse, setWarehouse] = useState("");
    const [movementType, setMovementType] = useState<MovementType>("receipt");
    const [quantity, setQuantity] = useState("");
    const [referenceType, setReferenceType] = useState<ReferenceType>("purchase_order");
    const [referenceId, setReferenceId] = useState("");
    const [note, setNote] = useState("");

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await create({
                product,
                warehouse,
                movement_type: movementType,
                quantity,
                reference_type: referenceType,
                reference_id: referenceId,
                note,
                idempotency_key: uuidv4(),
            });
            onSuccess();
        } catch {
            // Error handled by store
        }
    };

    return (
        <form className="inv-form" onSubmit={handleSubmit}>
            {mutationError && <div className="inv-alert inv-alert-danger">{mutationError.message}</div>}

            <div className="inv-grid-2">
                <div className="inv-form-group">
                    <label className="inv-label">Product ID</label>
                    <input type="text" className="inv-input" value={product} onChange={(e) => setProduct(e.target.value)} required placeholder="UUID" />
                </div>
                <div className="inv-form-group">
                    <label className="inv-label">Warehouse ID</label>
                    <input type="text" className="inv-input" value={warehouse} onChange={(e) => setWarehouse(e.target.value)} required placeholder="UUID" />
                </div>
            </div>

            <div className="inv-grid-2">
                <div className="inv-form-group">
                    <label className="inv-label">Movement Type</label>
                    <select className="inv-input" value={movementType} onChange={(e) => setMovementType(e.target.value as MovementType)}>
                        {MOVEMENT_TYPE_OPTIONS.map((opt) => (
                            <option key={opt.value} value={opt.value}>{opt.label}</option>
                        ))}
                    </select>
                </div>
                <div className="inv-form-group">
                    <label className="inv-label">Quantity</label>
                    <input type="number" step="0.0001" className="inv-input" value={quantity} onChange={(e) => setQuantity(e.target.value)} required placeholder="0.0000" />
                </div>
            </div>

            <div className="inv-grid-2">
                <div className="inv-form-group">
                    <label className="inv-label">Reference Type</label>
                    <select className="inv-input" value={referenceType} onChange={(e) => setReferenceType(e.target.value as ReferenceType)}>
                        {REFERENCE_TYPE_OPTIONS.map((opt) => (
                            <option key={opt.value} value={opt.value}>{opt.label}</option>
                        ))}
                    </select>
                </div>
                <div className="inv-form-group">
                    <label className="inv-label">Reference ID</label>
                    <input type="text" className="inv-input" value={referenceId} onChange={(e) => setReferenceId(e.target.value)} required placeholder="e.g. PO-123" />
                </div>
            </div>

            <div className="inv-form-group">
                <label className="inv-label">Note (Optional)</label>
                <textarea className="inv-input" value={note} onChange={(e) => setNote(e.target.value)} rows={3} />
            </div>

            <div className="inv-form-actions">
                <button type="button" className="inv-btn inv-btn-secondary" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="inv-btn inv-btn-primary" disabled={mutationLoading}>
                    {mutationLoading ? "Recording..." : "Record Movement"}
                </button>
            </div>
        </form>
    );
};

export default MovementCreateForm;