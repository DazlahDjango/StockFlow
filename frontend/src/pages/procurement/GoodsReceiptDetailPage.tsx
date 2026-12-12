import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useProcurementContext } from "@/contexts/procurement";
import { useGoodsReceipts } from "@/hooks/procurement";
import {
    GoodsReceiptCancelDialog,
    GoodsReceiptDeleteDialog,
    GoodsReceiptDetail,
    GoodsReceiptPostDialog,
    GoodsReceiptReverseDialog,
} from "@/components/procurement/goodsReceipts";

export const GoodsReceiptDetailPage = () => {
    const navigate = useNavigate();
    const { receiptId = "" } = useParams();
    const { tenantSlug } = useProcurementContext();
    const { post, cancel, reverse, remove, mutationLoading, mutationError, clearError } = useGoodsReceipts();
    const [postOpen, setPostOpen] = useState(false);
    const [cancelOpen, setCancelOpen] = useState(false);
    const [reverseOpen, setReverseOpen] = useState(false);
    const [deleteOpen, setDeleteOpen] = useState(false);
    const base = `/t/${tenantSlug}/procurement/receipts`;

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
            <GoodsReceiptDetail
                receiptId={receiptId}
                onEdit={() => navigate(`${base}/${receiptId}/edit`)}
                onPost={() => { clearError(); setPostOpen(true); }}
                onCancel={() => { clearError(); setCancelOpen(true); }}
                onReverse={() => { clearError(); setReverseOpen(true); }}
                onDelete={() => { clearError(); setDeleteOpen(true); }}
            />
            <GoodsReceiptPostDialog open={postOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={() => run(() => post(tenantSlug, receiptId), () => setPostOpen(false))} onCancel={() => setPostOpen(false)} />
            <GoodsReceiptCancelDialog open={cancelOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={(reason) => run(() => cancel(tenantSlug, receiptId, { reason }), () => setCancelOpen(false))} onCancel={() => setCancelOpen(false)} />
            <GoodsReceiptReverseDialog open={reverseOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={(reason) => run(() => reverse(tenantSlug, receiptId, { reason }), () => setReverseOpen(false))} onCancel={() => setReverseOpen(false)} />
            <GoodsReceiptDeleteDialog open={deleteOpen} loading={mutationLoading} error={mutationError?.message ?? null} onConfirm={() => run(async () => { await remove(tenantSlug, receiptId); navigate(base); }, () => setDeleteOpen(false))} onCancel={() => setDeleteOpen(false)} />
        </>
    );
};

export default GoodsReceiptDetailPage;