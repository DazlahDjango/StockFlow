import { type FC, useState } from "react";
import { useReservations } from "@/hooks/inventory";
import { REFERENCE_TYPE_OPTIONS } from "@/constants/custom/inventory";
import type { ReferenceType } from "@/types/inventory";

interface ReservationCreateFormProps {
    tenantSlug: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const ReservationCreateForm: FC<ReservationCreateFormProps> = ({ tenantSlug, onSuccess, onCancel }) => {
    const { create, mutationLoading, mutationError } = useReservations(tenantSlug);
    const [product, setProduct] = useState("");
    const [warehouse, setWarehouse] = useState("");
    const [quantity, setQuantity] = useState("");
    const [referenceType, setReferenceType] = useState<ReferenceType>("sales_order");
    const [referenceId, setReferenceId] = useState("");
    const [expiresAt, setExpiresAt] = useState("");

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await create({
                product,
                warehouse,
                quantity,
                reference_type: referenceType,
                reference_id: referenceId,
                expires_at: expiresAt ? new Date(expiresAt).toISOString() : null,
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
                    <label className="inv-label">Quantity</label>
                    <input type="number" step="0.0001" className="inv-input" value={quantity} onChange={(e) => setQuantity(e.target.value)} required placeholder="0.0000" />
                </div>
                <div className="inv-form-group">
                    <label className="inv-label">Expiry Date (Optional)</label>
                    <input type="datetime-local" className="inv-input" value={expiresAt} onChange={(e) => setExpiresAt(e.target.value)} />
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
                    <input type="text" className="inv-input" value={referenceId} onChange={(e) => setReferenceId(e.target.value)} required placeholder="e.g. SO-123" />
                </div>
            </div>

            <div className="inv-form-actions">
                <button type="button" className="inv-btn inv-btn-secondary" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="inv-btn inv-btn-primary" disabled={mutationLoading}>
                    {mutationLoading ? "Creating..." : "Create Reservation"}
                </button>
            </div>
        </form>
    );
};

export default ReservationCreateForm;