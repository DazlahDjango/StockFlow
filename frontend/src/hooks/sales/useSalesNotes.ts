// frontend/src/hooks/sales/useSalesNotes.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchNotes,
    fetchNote,
    createNote,
    updateNote,
    deleteNote,
    pinNote,
    unpinNote,
    selectNotes,
    selectNotesLoading,
    selectNoteById,
    selectNoteDetail,
    selectPinnedNotes,
    selectNotesByOrder,
    selectNotesByCustomer,
} from "@/store/sales";
import type { SalesNote, SalesNoteCreatePayload, SalesNoteFilters, SalesNoteListItem, SalesNoteUpdatePayload } from "@/types/sales";

export interface UseSalesNotesResult {
    items: SalesNoteListItem[];
    loading: boolean;
    pinned: SalesNoteListItem[];
    detail: SalesNote | null;
    fetchAll: (filters?: SalesNoteFilters) => Promise<void>;
    fetchOne: (noteId: string) => Promise<SalesNote>;
    create: (payload: SalesNoteCreatePayload) => Promise<SalesNote>;
    update: (noteId: string, payload: SalesNoteUpdatePayload) => Promise<SalesNote>;
    remove: (noteId: string) => Promise<void>;
    pin: (noteId: string) => Promise<SalesNote>;
    unpin: (noteId: string) => Promise<SalesNote>;
    forOrder: (orderId: string) => SalesNoteListItem[];
    forCustomer: (customerId: string) => SalesNoteListItem[];
    getById: (noteId: string) => SalesNoteListItem | null;
}

export const useSalesNotes = (tenantSlug: string): UseSalesNotesResult => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectNotes);
    const loading = useAppSelector(selectNotesLoading);
    const pinned = useAppSelector(selectPinnedNotes);
    const detail = useAppSelector(selectNoteDetail);

    const fetchAll = useCallback(async (filters?: SalesNoteFilters) => { await dispatch(fetchNotes({ tenantSlug, filters })).unwrap(); }, [dispatch, tenantSlug]);
    const fetchOne = useCallback(async (noteId: string) => dispatch(fetchNote({ tenantSlug, noteId })).unwrap(), [dispatch, tenantSlug]);
    const create = useCallback(async (payload: SalesNoteCreatePayload) => dispatch(createNote({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback(async (noteId: string, payload: SalesNoteUpdatePayload) => dispatch(updateNote({ tenantSlug, noteId, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback(async (noteId: string) => { await dispatch(deleteNote({ tenantSlug, noteId })).unwrap(); }, [dispatch, tenantSlug]);
    const pin = useCallback(async (noteId: string) => dispatch(pinNote({ tenantSlug, noteId })).unwrap(), [dispatch, tenantSlug]);
    const unpin = useCallback(async (noteId: string) => dispatch(unpinNote({ tenantSlug, noteId })).unwrap(), [dispatch, tenantSlug]);
    const forOrder = useCallback((orderId: string) => selectNotesByOrder({ sales: { notes: { notes: { items, byId: {}, meta: { page: 1, pageSize: 25, totalCount: 0, totalPages: 1 }, filters: {}, loading: false, error: null, lastUpdated: null } } } } as never, orderId), [items]);
    const forCustomer = useCallback((customerId: string) => selectNotesByCustomer({ sales: { notes: { notes: { items, byId: {}, meta: { page: 1, pageSize: 25, totalCount: 0, totalPages: 1 }, filters: {}, loading: false, error: null, lastUpdated: null } } } } as never, customerId), [items]);
    const getById = useCallback((noteId: string) => selectNoteById({ sales: { notes: { notes: { items, byId: {}, meta: { page: 1, pageSize: 25, totalCount: 0, totalPages: 1 }, filters: {}, loading: false, error: null, lastUpdated: null } } } } as never, noteId), [items]);

    return useMemo(() => ({ items, loading, pinned, detail, fetchAll, fetchOne, create, update, remove, pin, unpin, forOrder, forCustomer, getById }), [items, loading, pinned, detail, fetchAll, fetchOne, create, update, remove, pin, unpin, forOrder, forCustomer, getById]);
};