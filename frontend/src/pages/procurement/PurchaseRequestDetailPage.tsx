import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { usePurchaseRequestDetail, usePurchaseRequests } from "@/hooks/procurement";
import { PurchaseRequestCancelDialog, PurchaseRequestConvertDialog, PurchaseRequestDeleteDialog, PurchaseRequestDetail, PurchaseRequestSubmitDialog } from "@/components/procurement/purchaseRequests";

export const PurchaseRequestDetailPage = () => {
    const navigate = useNavigate();
    const { requestId = "" } = useParams();
    const { tenantSlug } = useProcurementContext();
    const { item } = usePurchaseRequestDetail();
    const { submit, cancel, convert, remove, mutationLoading, mutationError, clearError } = usePurchaseRequests();
    const [submitOpen, setSubmitOpen] = useState(false);
    const [cancelOpen, setCancelOpen] = useState(false);
    const [convertOpen, setConvertOpen] = useState(false);
    const [deleteOpen, setDeleteOpen] = useState(false);
    const base = `/t/${tenantSlug}/procurement/requests`;

    const handleSubmit = async () => {
        try {
            await submit(tenantSlug, requestId);
            setSubmitOpen(false);
        } catch {
            // surfaced via mutationError
        }
    };

    const handleCancel = async (reason: string) => {
        try {
            await cancel(tenantSlug, requestId, { reason });
            setCancelOpen(false);
        } catch {
            // surfaced via mutationError
        }
    };

    const handleConvert = async (payload: { supplier: string; destination_warehouse?: string | null; priority?: string }) => {
        try {
            const result = await convert(tenantSlug, requestId, payload);
            setConvertOpen(false);
            navigate(`/t/${tenantSlug}/procurement/orders/${result.purchase_order_id}`);
        } catch {
            // surfaced via mutationError
        }
    };

    const handleDelete = async () => {
        try {
            await remove(tenantSlug, requestId);
            setDeleteOpen(false);
            navigate(base);
        } catch {
            // surfaced via mutationError
        }
    };

    return (
        <>
            <PurchaseRequestDetail
                requestId={requestId}
                onEdit={() => navigate(`${base}/${requestId}/edit`)}
                onSubmit={() => { clearError(); setSubmitOpen(true); }}
                onCancel={() => { clearError(); setCancelOpen(true); }}
                onConvert={() => { clearError(); setConvertOpen(true); }}
                onDelete={() => { clearError(); setDeleteOpen(true); }}
            />
            <PurchaseRequestSubmitDialog open={submitOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={handleSubmit} onCancel={() => setSubmitOpen(false)} />
            <PurchaseRequestCancelDialog open={cancelOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={handleCancel} onCancel={() => setCancelOpen(false)} />
            <PurchaseRequestConvertDialog open={convertOpen} request={item} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={handleConvert} onCancel={() => setConvertOpen(false)} />
            <PurchaseRequestDeleteDialog open={deleteOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={handleDelete} onCancel={() => setDeleteOpen(false)} />
        </>
    );
};

export default PurchaseRequestDetailPage;