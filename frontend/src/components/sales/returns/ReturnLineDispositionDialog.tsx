// frontend/src/components/sales/returns/ReturnLineDispositionDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useReturns } from "@/hooks/sales";
import type { ReturnDisposition } from "@/types/sales";

interface ReturnLineDispositionDialogProps {
    tenantSlug: string;
    returnId: string;
    lineId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReturnLineDispositionDialog = ({ tenantSlug, returnId, lineId, isOpen, onClose, onSuccess }: ReturnLineDispositionDialogProps) => {
    const { setLineDisposition } = useReturns(tenantSlug);
    const [disposition, setDisposition] = useState<ReturnDisposition>("restock");
    const [notes, setNotes] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await setLineDisposition(returnId, { line_id: lineId, disposition, notes });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Set Disposition" description={
            <div className="sls-mt-4">
                <SalesFormField label="Disposition" required>
                    <select className="sls-select" value={disposition} onChange={(e) => setDisposition(e.target.value as ReturnDisposition)}>
                        <option value="restock">Restock</option>
                        <option value="quarantine">Quarantine</option>
                        <option value="scrap">Scrap</option>
                        <option value="return_to_supplier">Return to Supplier</option>
                        <option value="repair">Repair</option>
                        <option value="pending_inspection">Pending Inspection</option>
                    </select>
                </SalesFormField>
                <SalesFormField label="Notes">
                    <textarea className="sls-textarea" rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Set Disposition" variant="primary" isLoading={isLoading} />
    );
};

export default ReturnLineDispositionDialog;