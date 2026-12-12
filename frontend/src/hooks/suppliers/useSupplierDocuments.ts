// frontend/src/hooks/suppliers/useSupplierDocuments.ts

import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchDocuments, fetchDocumentDetail, createDocument, updateDocument, deleteDocument,
    restoreDocument, replaceDocument, approveDocument, rejectDocument, expireDocument, verifyDocument,
    resetDocumentState,
    selectDocumentItems, selectDocumentDetail, selectDocumentLoading, selectDocumentError
} from "@/store/suppliers";
import type { SupplierDocumentCreatePayload, SupplierDocumentUpdatePayload, SupplierDocumentReplacePayload, SupplierDocumentRejectPayload } from "@/types/suppliers";

export const useSupplierDocuments = (tenantSlug: string, supplierId: number) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectDocumentItems);
    const detail = useAppSelector(selectDocumentDetail);
    const loading = useAppSelector(selectDocumentLoading);
    const error = useAppSelector(selectDocumentError);

    useEffect(() => {
        if (supplierId) {
            dispatch(fetchDocuments({ tenantSlug, supplierId }));
        }
        return () => { dispatch(resetDocumentState()); };
    }, [dispatch, tenantSlug, supplierId]);

    const get = useCallback((id: number, signal?: AbortSignal) => dispatch(fetchDocumentDetail({ tenantSlug, supplierId, id, signal })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const create = useCallback((payload: SupplierDocumentCreatePayload) => dispatch(createDocument({ tenantSlug, supplierId, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const update = useCallback((id: number, payload: SupplierDocumentUpdatePayload) => dispatch(updateDocument({ tenantSlug, supplierId, id, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const remove = useCallback((id: number) => dispatch(deleteDocument({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const restore = useCallback((id: number) => dispatch(restoreDocument({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const replace = useCallback((id: number, payload: SupplierDocumentReplacePayload) => dispatch(replaceDocument({ tenantSlug, supplierId, id, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const approve = useCallback((id: number) => dispatch(approveDocument({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const reject = useCallback((id: number, payload: SupplierDocumentRejectPayload) => dispatch(rejectDocument({ tenantSlug, supplierId, id, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const expire = useCallback((id: number) => dispatch(expireDocument({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const verify = useCallback((id: number) => dispatch(verifyDocument({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);

    return { items, detail, loading, error, get, create, update, remove, restore, replace, approve, reject, expire, verify };
};