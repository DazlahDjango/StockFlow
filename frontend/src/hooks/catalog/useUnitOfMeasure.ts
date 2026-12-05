// frontend/src/hooks/catalog/useUnitOfMeasure.ts

import { useCallback, useEffect, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchUnitsOfMeasure,
    fetchUnitOfMeasureDetail,
    createUnitOfMeasure,
    updateUnitOfMeasure,
    deleteUnitOfMeasure,
    activateUnitOfMeasure,
    restoreUnitOfMeasure,
    clearUnitOfMeasureError,
    setUnitOfMeasureSelected,
    selectUnitsOfMeasure,
    selectUnitOfMeasureState,
} from "@/store/catalog";
import type { UnitOfMeasureCreatePayload, UnitOfMeasureFilters, UnitOfMeasureUpdatePayload } from "@/types/catalog";

export const useUnitOfMeasure = (tenantSlug: string, filters?: UnitOfMeasureFilters) => {
    const dispatch = useAppDispatch();
    const state = useAppSelector(selectUnitOfMeasureState);
    const items = useAppSelector(selectUnitsOfMeasure);

    useEffect(() => {
        if (!tenantSlug) return;
        const promise = dispatch(fetchUnitsOfMeasure({ tenantSlug, filters }));
        return () => { promise.abort(); };
    }, [dispatch, tenantSlug, JSON.stringify(filters)]);

    const fetchList = useCallback((overrideFilters?: UnitOfMeasureFilters) => dispatch(fetchUnitsOfMeasure({ tenantSlug, filters: overrideFilters ?? filters })), [dispatch, tenantSlug, filters]);
    const fetchDetail = useCallback((id: string) => dispatch(fetchUnitOfMeasureDetail({ tenantSlug, id })), [dispatch, tenantSlug]);
    const create = useCallback((payload: UnitOfMeasureCreatePayload) => dispatch(createUnitOfMeasure({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback((id: string, payload: UnitOfMeasureUpdatePayload) => dispatch(updateUnitOfMeasure({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback((id: string) => dispatch(deleteUnitOfMeasure({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const activate = useCallback((id: string) => dispatch(activateUnitOfMeasure({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const restore = useCallback((id: string) => dispatch(restoreUnitOfMeasure({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const clearError = useCallback(() => dispatch(clearUnitOfMeasureError()), [dispatch]);
    const select = useCallback((item: typeof items[0] | null) => dispatch(setUnitOfMeasureSelected(item)), [dispatch]);

    return useMemo(() => ({
        items,
        selected: state.selected,
        loading: state.loading,
        creating: state.creating,
        updating: state.updating,
        deleting: state.deleting,
        actioning: state.actioning,
        error: state.error,
        pagination: { count: state.count, page: state.page, totalPages: state.totalPages, hasNext: state.next !== null, hasPrevious: state.previous !== null },
        fetchList, fetchDetail, create, update, remove, activate, restore, clearError, select,
    }), [items, state, fetchList, fetchDetail, create, update, remove, activate, restore, clearError, select]);
};