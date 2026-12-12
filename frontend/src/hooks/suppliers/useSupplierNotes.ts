// frontend/src/hooks/suppliers/useSupplierNotes.ts

import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchNotes, fetchNoteDetail, createNote, updateNote, deleteNote, restoreNote,
    pinNote, unpinNote, changeNoteVisibility, resetNoteState,
    selectNoteItems, selectNoteDetail, selectNoteLoading, selectNoteError
} from "@/store/suppliers";
import type { SupplierNoteCreatePayload, SupplierNoteUpdatePayload, SupplierNoteVisibilityPayload } from "@/types/suppliers";

export const useSupplierNotes = (tenantSlug: string, supplierId: number) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectNoteItems);
    const detail = useAppSelector(selectNoteDetail);
    const loading = useAppSelector(selectNoteLoading);
    const error = useAppSelector(selectNoteError);

    useEffect(() => {
        if (supplierId) {
            dispatch(fetchNotes({ tenantSlug, supplierId }));
        }
        return () => { dispatch(resetNoteState()); };
    }, [dispatch, tenantSlug, supplierId]);

    const get = useCallback((id: number, signal?: AbortSignal) => dispatch(fetchNoteDetail({ tenantSlug, supplierId, id, signal })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const create = useCallback((payload: SupplierNoteCreatePayload) => dispatch(createNote({ tenantSlug, supplierId, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const update = useCallback((id: number, payload: SupplierNoteUpdatePayload) => dispatch(updateNote({ tenantSlug, supplierId, id, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const remove = useCallback((id: number) => dispatch(deleteNote({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const restore = useCallback((id: number) => dispatch(restoreNote({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const pin = useCallback((id: number) => dispatch(pinNote({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const unpin = useCallback((id: number) => dispatch(unpinNote({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const changeVisibility = useCallback((id: number, payload: SupplierNoteVisibilityPayload) => dispatch(changeNoteVisibility({ tenantSlug, supplierId, id, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);

    return { items, detail, loading, error, get, create, update, remove, restore, pin, unpin, changeVisibility };
};