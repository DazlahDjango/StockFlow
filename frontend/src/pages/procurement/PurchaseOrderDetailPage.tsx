import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { usePurchaseOrders } from "@/hooks/procurement";
import {
    PurchaseOrderApproveDialog,
    PurchaseOrderCancelDialog,
    PurchaseOrderCloseDialog,
    PurchaseOrderDeleteDialog,
    PurchaseOrderDetail,
    PurchaseOrderRejectDialog,
    PurchaseOrderSubmitDialog,
} from "@/components/procurement/purchaseOrders";

export const PurchaseOrderDetailPage = () => {
    const navigate = useNavigate();
    const { orderId = "" } = useParams();
    const { tenantSlug } = useProcurementContext();
    const { submit, approve, reject, cancel, close, remove, mutationLoading, mutationError, clearError } = usePurchaseOrders();
    const [submitOpen, setSubmitOpen] = useState(false);
    const [approveOpen, setApproveOpen] = useState(false);
    const [rejectOpen, setRejectOpen] = useState(false);
    const [cancelOpen, setCancelOpen] = useState(false);
    const [closeOpen, setCloseOpen] = useState(false);
    const [deleteOpen, setDeleteOpen] = useState(false);
    const base = `/t/${tenantSlug}/procurement/orders`;

    const run = async (action: () => Promise<unknown>, closeFn: () => void) => {
        try {
            await action();
            closeFn();
        } catch {
            // surfaced via mutationError
        }
    };

    return (
        <>
            <PurchaseOrderDetail
                orderId={orderId}
                onEdit={() => navigate(`${base}/${orderId}/edit`)}
                onSubmit={() => { clearError(); setSubmitOpen(true); }}
                onApprove={() => { clearError(); setApproveOpen(true); }}
                onReject={() => { clearError(); setRejectOpen(true); }}
                onCancel={() => { clearError(); setCancelOpen(true); }}
                onClose={() => { clearError(); setCloseOpen(true); }}
                onDelete={() => { clearError(); setDeleteOpen(true); }}
            />
            <PurchaseOrderSubmitDialog open={submitOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={() => run(() => submit(tenantSlug, orderId), () => setSubmitOpen(false))} onCancel={() => setSubmitOpen(false)} />
            <PurchaseOrderApproveDialog open={approveOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={(note) => run(() => approve(tenantSlug, orderId, { note }), () => setApproveOpen(false))} onCancel={() => setApproveOpen(false)} />
            <PurchaseOrderRejectDialog open={rejectOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={(reason) => run(() => reject(tenantSlug, orderId, { reason }), () => setRejectOpen(false))} onCancel={() => setRejectOpen(false)} />
            <PurchaseOrderCancelDialog open={cancelOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={(reason) => run(() => cancel(tenantSlug, orderId, { reason }), () => setCancelOpen(false))} onCancel={() => setCancelOpen(false)} />
            <PurchaseOrderCloseDialog open={closeOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={() => run(() => close(tenantSlug, orderId), () => setCloseOpen(false))} onCancel={() => setCloseOpen(false)} />
            <PurchaseOrderDeleteDialog open={deleteOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={() => run(async () => { await remove(tenantSlug, orderId); navigate(base); }, () => setDeleteOpen(false))} onCancel={() => setDeleteOpen(false)} />
        </>
    );
};

export default PurchaseOrderDetailPage;