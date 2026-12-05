// frontend/src/store/catalog/slices/unitOfMeasure.slice.ts

import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { unitOfMeasureService, type CatalogApiError } from "@/services/catalog";
import type { UnitOfMeasure, UnitOfMeasureCreatePayload, UnitOfMeasureDetail, UnitOfMeasureFilters, UnitOfMeasureUpdatePayload } from "@/types/catalog";
import { createMutationState, createPaginatedState, type CatalogState } from "../types";

type UnitOfMeasureSliceState = CatalogState["unitsOfMeasure"];

const initialState: UnitOfMeasureSliceState = {
    ...createPaginatedState<UnitOfMeasure>(),
    ...createMutationState(),
    selected: null,
};

interface FetchListArgs {
    tenantSlug: string;
    filters?: UnitOfMeasureFilters;
    signal?: AbortSignal;
}

interface FetchDetailArgs {
    tenantSlug: string;
    id: string;
    signal?: AbortSignal;
}

interface CreateArgs {
    tenantSlug: string;
    payload: UnitOfMeasureCreatePayload;
}

interface UpdateArgs {
    tenantSlug: string;
    id: string;
    payload: UnitOfMeasureUpdatePayload;
}

interface DeleteArgs {
    tenantSlug: string;
    id: string;
}

interface ActionArgs {
    tenantSlug: string;
    id: string;
}

export const fetchUnitsOfMeasure = createAsyncThunk<{ items: UnitOfMeasure[]; count: number; page: number; pageSize: number; totalPages: number; next: string | null; previous: string | null }, FetchListArgs, { rejectValue: CatalogApiError }>(
    "catalog/unitsOfMeasure/fetchList",
    async ({ tenantSlug, filters, signal }, { rejectWithValue }) => {
        try {
            const result = await unitOfMeasureService.list(tenantSlug, filters, { signal });
            return {
                items: result.items,
                count: result.pagination.count ?? 0,
                page: result.pagination.page ?? 1,
                pageSize: result.pagination.page_size ?? 25,
                totalPages: result.pagination.num_pages ?? result.pagination.total_pages ?? 0,
                next: result.pagination.next ?? null,
                previous: result.pagination.previous ?? null,
            };
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const fetchUnitOfMeasureDetail = createAsyncThunk<UnitOfMeasureDetail, FetchDetailArgs, { rejectValue: CatalogApiError }>(
    "catalog/unitsOfMeasure/fetchDetail",
    async ({ tenantSlug, id, signal }, { rejectWithValue }) => {
        try {
            return await unitOfMeasureService.getDetail(tenantSlug, id, { signal });
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const createUnitOfMeasure = createAsyncThunk<UnitOfMeasureDetail, CreateArgs, { rejectValue: CatalogApiError }>(
    "catalog/unitsOfMeasure/create",
    async ({ tenantSlug, payload }, { rejectWithValue }) => {
        try {
            return await unitOfMeasureService.create(tenantSlug, payload) as UnitOfMeasureDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const updateUnitOfMeasure = createAsyncThunk<UnitOfMeasureDetail, UpdateArgs, { rejectValue: CatalogApiError }>(
    "catalog/unitsOfMeasure/update",
    async ({ tenantSlug, id, payload }, { rejectWithValue }) => {
        try {
            return await unitOfMeasureService.patch(tenantSlug, id, payload) as UnitOfMeasureDetail;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const deleteUnitOfMeasure = createAsyncThunk<void, DeleteArgs, { rejectValue: CatalogApiError }>(
    "catalog/unitsOfMeasure/delete",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            await unitOfMeasureService.delete(tenantSlug, id);
            return;
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const activateUnitOfMeasure = createAsyncThunk<UnitOfMeasureDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/unitsOfMeasure/activate",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await unitOfMeasureService.activate(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

export const restoreUnitOfMeasure = createAsyncThunk<UnitOfMeasureDetail, ActionArgs, { rejectValue: CatalogApiError }>(
    "catalog/unitsOfMeasure/restore",
    async ({ tenantSlug, id }, { rejectWithValue }) => {
        try {
            return await unitOfMeasureService.restore(tenantSlug, id);
        } catch (error) {
            return rejectWithValue(error as CatalogApiError);
        }
    },
);

const upsertUnitOfMeasure = (state: UnitOfMeasureSliceState, uom: UnitOfMeasure) => {
    const index = state.items.findIndex((item) => item.id === uom.id);
    if (index >= 0) {
        state.items[index] = uom;
    } else {
        state.items.push(uom);
    }
    if (state.selected && state.selected.id === uom.id) {
        state.selected = uom;
    }
};

const unitOfMeasureSlice = createSlice({
    name: "catalog/unitsOfMeasure",
    initialState,
    reducers: {
        clearUnitOfMeasureError(state) {
            state.error = null;
        },
        clearUnitOfMeasureSelected(state) {
            state.selected = null;
        },
        setUnitOfMeasureSelected(state, action: PayloadAction<UnitOfMeasure | null>) {
            state.selected = action.payload;
        },
        resetUnitsOfMeasure() {
            return { ...createPaginatedState<UnitOfMeasure>(), ...createMutationState(), selected: null };
        },
    },
    extraReducers: (builder) => {
        builder.addCase(fetchUnitsOfMeasure.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchUnitsOfMeasure.fulfilled, (state, action) => {
            state.loading = false;
            state.items = action.payload.items;
            state.count = action.payload.count;
            state.page = action.payload.page;
            state.pageSize = action.payload.pageSize;
            state.totalPages = action.payload.totalPages;
            state.next = action.payload.next;
            state.previous = action.payload.previous;
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchUnitsOfMeasure.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(fetchUnitOfMeasureDetail.pending, (state) => {
            state.loading = true;
            state.error = null;
        });
        builder.addCase(fetchUnitOfMeasureDetail.fulfilled, (state, action) => {
            state.loading = false;
            state.selected = action.payload;
            upsertUnitOfMeasure(state, action.payload);
            state.lastFetchedAt = Date.now();
        });
        builder.addCase(fetchUnitOfMeasureDetail.rejected, (state, action) => {
            state.loading = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(createUnitOfMeasure.pending, (state) => {
            state.creating = true;
            state.error = null;
        });
        builder.addCase(createUnitOfMeasure.fulfilled, (state, action) => {
            state.creating = false;
            upsertUnitOfMeasure(state, action.payload);
            state.count += 1;
        });
        builder.addCase(createUnitOfMeasure.rejected, (state, action) => {
            state.creating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(updateUnitOfMeasure.pending, (state) => {
            state.updating = true;
            state.error = null;
        });
        builder.addCase(updateUnitOfMeasure.fulfilled, (state, action) => {
            state.updating = false;
            upsertUnitOfMeasure(state, action.payload);
        });
        builder.addCase(updateUnitOfMeasure.rejected, (state, action) => {
            state.updating = false;
            state.error = action.payload ?? null;
        });

        builder.addCase(deleteUnitOfMeasure.pending, (state) => {
            state.deleting = true;
            state.error = null;
        });
        builder.addCase(deleteUnitOfMeasure.fulfilled, (state, action) => {
            state.deleting = false;
            state.items = state.items.filter((item) => item.id !== action.meta.arg.id);
            state.count = Math.max(0, state.count - 1);
            if (state.selected && state.selected.id === action.meta.arg.id) {
                state.selected = null;
            }
        });
        builder.addCase(deleteUnitOfMeasure.rejected, (state, action) => {
            state.deleting = false;
            state.error = action.payload ?? null;
        });

        const actionCases = [activateUnitOfMeasure, restoreUnitOfMeasure] as const;
        for (const thunk of actionCases) {
            builder.addCase(thunk.pending, (state) => {
                state.actioning = true;
                state.error = null;
            });
            builder.addCase(thunk.fulfilled, (state, action) => {
                state.actioning = false;
                upsertUnitOfMeasure(state, action.payload);
            });
            builder.addCase(thunk.rejected, (state, action) => {
                state.actioning = false;
                state.error = action.payload ?? null;
            });
        }
    },
});

export const { clearUnitOfMeasureError, clearUnitOfMeasureSelected, setUnitOfMeasureSelected, resetUnitsOfMeasure } = unitOfMeasureSlice.actions;
export const unitOfMeasureReducer = unitOfMeasureSlice.reducer;
export type { UnitOfMeasureSliceState };