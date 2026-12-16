// frontend/src/hooks/reporting/useSavedReports.ts

import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    clearSavedReportErrors,
    createSavedReport,
    deleteSavedReport,
    fetchSavedReport,
    fetchSavedReports,
    resetSavedReports,
    runSavedReport,
    selectCurrentSavedReport,
    selectCurrentSavedReportError,
    selectCurrentSavedReportLoading,
    selectSavedReportCreateError,
    selectSavedReportCreateLoading,
    selectSavedReportDeleteError,
    selectSavedReportDeleteLoading,
    selectSavedReportHasAnyError,
    selectSavedReportLastRunResult,
    selectSavedReportRunError,
    selectSavedReportRunLoading,
    selectSavedReportShareError,
    selectSavedReportShareLoading,
    selectSavedReportUpdateError,
    selectSavedReportUpdateLoading,
    selectSavedReports,
    selectSavedReportsError,
    selectSavedReportsIsEmpty,
    selectSavedReportsLoading,
    setDefaultSavedReport,
    shareSavedReport,
    unshareSavedReport,
    updateSavedReport,
} from "@/store/reporting";
import type {
    SavedReportCreateRequest,
    SavedReportListParams,
    SavedReportShareRequest,
    SavedReportUpdateRequest,
} from "@/types/reporting";

export interface UseSavedReportsOptions {
    slug: string;
    autoLoad?: boolean;
}

export interface UseSavedReportsResult {
    list: ReturnType<typeof selectSavedReports>;
    listLoading: boolean;
    listError: string | null;
    listEmpty: boolean;
    current: ReturnType<typeof selectCurrentSavedReport>;
    currentLoading: boolean;
    currentError: string | null;
    createLoading: boolean;
    createError: string | null;
    updateLoading: boolean;
    updateError: string | null;
    deleteLoading: boolean;
    deleteError: string | null;
    shareLoading: boolean;
    shareError: string | null;
    runLoading: boolean;
    runError: string | null;
    lastRunResult: ReturnType<typeof selectSavedReportLastRunResult>;
    hasError: boolean;
    load: (params?: SavedReportListParams) => Promise<void>;
    loadOne: (id: number | string) => Promise<void>;
    create: (payload: SavedReportCreateRequest) => Promise<ReturnType<typeof createSavedReport.fulfilled>["payload"]>;
    update: (id: number | string, payload: SavedReportUpdateRequest) => Promise<void>;
    remove: (id: number | string) => Promise<void>;
    share: (id: number | string, payload: SavedReportShareRequest) => Promise<void>;
    unshare: (id: number | string) => Promise<void>;
    setDefault: (id: number | string) => Promise<void>;
    run: (id: number | string) => Promise<unknown>;
    clearErrors: () => void;
    reset: () => void;
}

export const useSavedReports = (options: UseSavedReportsOptions): UseSavedReportsResult => {
    const { slug } = options;
    const dispatch = useAppDispatch();
    const list = useAppSelector(selectSavedReports);
    const listLoading = useAppSelector(selectSavedReportsLoading);
    const listError = useAppSelector(selectSavedReportsError);
    const listEmpty = useAppSelector(selectSavedReportsIsEmpty);
    const current = useAppSelector(selectCurrentSavedReport);
    const currentLoading = useAppSelector(selectCurrentSavedReportLoading);
    const currentError = useAppSelector(selectCurrentSavedReportError);
    const createLoading = useAppSelector(selectSavedReportCreateLoading);
    const createError = useAppSelector(selectSavedReportCreateError);
    const updateLoading = useAppSelector(selectSavedReportUpdateLoading);
    const updateError = useAppSelector(selectSavedReportUpdateError);
    const deleteLoading = useAppSelector(selectSavedReportDeleteLoading);
    const deleteError = useAppSelector(selectSavedReportDeleteError);
    const shareLoading = useAppSelector(selectSavedReportShareLoading);
    const shareError = useAppSelector(selectSavedReportShareError);
    const runLoading = useAppSelector(selectSavedReportRunLoading);
    const runError = useAppSelector(selectSavedReportRunError);
    const lastRunResult = useAppSelector(selectSavedReportLastRunResult);
    const hasError = useAppSelector(selectSavedReportHasAnyError);

    const load = useCallback(async (params?: SavedReportListParams) => { await dispatch(fetchSavedReports({ slug, params })); }, [dispatch, slug]);
    const loadOne = useCallback(async (id: number | string) => { await dispatch(fetchSavedReport({ slug, savedReportId: id })); }, [dispatch, slug]);

    const create = useCallback(
        async (payload: SavedReportCreateRequest) => {
            const action = await dispatch(createSavedReport({ slug, payload }));
            if (createSavedReport.fulfilled.match(action)) return action.payload;
            throw new Error(typeof action.payload === "string" ? action.payload : "Failed to create saved report.");
        },
        [dispatch, slug]
    );

    const update = useCallback(async (id: number | string, payload: SavedReportUpdateRequest) => { await dispatch(updateSavedReport({ slug, savedReportId: id, payload })); }, [dispatch, slug]);
    const remove = useCallback(async (id: number | string) => { await dispatch(deleteSavedReport({ slug, savedReportId: id })); }, [dispatch, slug]);
    const share = useCallback(async (id: number | string, payload: SavedReportShareRequest) => { await dispatch(shareSavedReport({ slug, savedReportId: id, payload })); }, [dispatch, slug]);
    const unshare = useCallback(async (id: number | string) => { await dispatch(unshareSavedReport({ slug, savedReportId: id })); }, [dispatch, slug]);
    const setDefault = useCallback(async (id: number | string) => { await dispatch(setDefaultSavedReport({ slug, savedReportId: id })); }, [dispatch, slug]);

    const run = useCallback(
        async (id: number | string) => {
            const action = await dispatch(runSavedReport({ slug, savedReportId: id }));
            if (runSavedReport.fulfilled.match(action)) return action.payload;
            throw new Error(typeof action.payload === "string" ? action.payload : "Failed to run saved report.");
        },
        [dispatch, slug]
    );

    const clearErrors = useCallback(() => dispatch(clearSavedReportErrors()), [dispatch]);
    const reset = useCallback(() => dispatch(resetSavedReports()), [dispatch]);

    return {
        list, listLoading, listError, listEmpty,
        current, currentLoading, currentError,
        createLoading, createError, updateLoading, updateError,
        deleteLoading, deleteError, shareLoading, shareError,
        runLoading, runError, lastRunResult, hasError,
        load, loadOne, create, update, remove, share, unshare, setDefault, run,
        clearErrors, reset,
    };
};