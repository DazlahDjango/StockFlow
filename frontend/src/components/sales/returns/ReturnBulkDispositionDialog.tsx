// frontend/src/components/sales/returns/ReturnBulkDispositionDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useReturns } from "@/hooks/sales";
import type { ReturnDisposition } from "@/types/sales";

interface ReturnBulkDispositionDialogProps {
    tenantSlug: string;
    returnId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReturnBulkDispositionDialog = ({ tenantSlug, returnId, isOpen, onClose, onSuccess }: ReturnBulkDispositionDialogProps) => {
    const { setBulkDisposition } = useReturns(tenantSlug);
    const [disposition, setDisposition] = useState<ReturnDisposition>("restock");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            const dispositions: Record<string, ReturnDisposition> = {};
            await setBulkDisposition(returnId, { dispositions });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Bulk Disposition" description={
            <div className="sls-mt-4">
                <p className="sls-mb-4">Set the same disposition for all unprocessed lines.</p>
                <SalesFormField label="Disposition" required>
                    <select className="sls-select" value={disposition} onChange={(e) => setDisposition(e.target.value as ReturnDisposition)}>
                        <option value="restock">Restock</option>
                        <option value="quarantine">Quarantine</option>
                        <option value="scrap">Scrap</option>
                        <option value="return_to_supplier">Return to Supplier</option>
                        <option value="repair">Repair</option>
                    </select>
                </SalesFormField>
            </div>
        } confirmLabel="Apply to All" variant="primary" isLoading={isLoading} />
    );
};

export default ReturnBulkDispositionDialog;