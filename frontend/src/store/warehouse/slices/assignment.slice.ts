import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import type { Assignment, AssignmentCreatePayload, AssignmentBulkAssignPayload, AssignmentUpdateRolePayload } from "@/types/warehouse";
import type { AssignmentListParams } from "@/services/warehouse/assignment.service";
import assignmentService from "@/services/warehouse/assignment.service";
import { serializeApiError } from "@/services/warehouse/errors";
import type { SerializableApiError } from "@/services/warehouse/errors";

export const fetchAssignments = createAsyncThunk<{ items: Assignment[]; pagination: any }, { slug: string; warehouseId: number | string; params?: AssignmentListParams }, { rejectValue: SerializableApiError }>("warehouse/assignment/list/fetch", async ({ slug, warehouseId, params }, { rejectWithValue }) => { try { return await assignmentService.list(slug, warehouseId, params); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const createAssignment = createAsyncThunk<Assignment, { slug: string; warehouseId: number | string; payload: AssignmentCreatePayload }, { rejectValue: SerializableApiError }>("warehouse/assignment/create", async ({ slug, warehouseId, payload }, { rejectWithValue }) => { try { return await assignmentService.create(slug, warehouseId, payload); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const bulkAssign = createAsyncThunk<{ created: Assignment[]; count: number }, { slug: string; warehouseId: number | string; payload: AssignmentBulkAssignPayload }, { rejectValue: SerializableApiError }>("warehouse/assignment/bulkAssign", async ({ slug, warehouseId, payload }, { rejectWithValue }) => { try { return await assignmentService.bulkAssign(slug, warehouseId, payload); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const updateAssignmentRole = createAsyncThunk<Assignment, { slug: string; warehouseId: number | string; id: number | string; payload: AssignmentUpdateRolePayload }, { rejectValue: SerializableApiError }>("warehouse/assignment/updateRole", async ({ slug, warehouseId, id, payload }, { rejectWithValue }) => { try { return await assignmentService.updateRole(slug, warehouseId, id, payload); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const setPrimaryAssignment = createAsyncThunk<Assignment, { slug: string; warehouseId: number | string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/assignment/setPrimary", async ({ slug, warehouseId, id }, { rejectWithValue }) => { try { return await assignmentService.setPrimary(slug, warehouseId, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const suspendAssignment = createAsyncThunk<Assignment, { slug: string; warehouseId: number | string; id: number | string; reason?: string }, { rejectValue: SerializableApiError }>("warehouse/assignment/suspend", async ({ slug, warehouseId, id, reason }, { rejectWithValue }) => { try { return await assignmentService.suspend(slug, warehouseId, id, reason); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const resumeAssignment = createAsyncThunk<Assignment, { slug: string; warehouseId: number | string; id: number | string }, { rejectValue: SerializableApiError }>("warehouse/assignment/resume", async ({ slug, warehouseId, id }, { rejectWithValue }) => { try { return await assignmentService.resume(slug, warehouseId, id); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });
export const revokeAssignment = createAsyncThunk<Assignment, { slug: string; warehouseId: number | string; id: number | string; reason?: string }, { rejectValue: SerializableApiError }>("warehouse/assignment/revoke", async ({ slug, warehouseId, id, reason }, { rejectWithValue }) => { try { return await assignmentService.revoke(slug, warehouseId, id, reason); } catch (error: any) { return rejectWithValue(serializeApiError(error)); } });

const initialState = { assignments: {}, assignment: {} } as any;

const assignmentSlice = createSlice({
    name: "warehouse/assignment",
    initialState,
    reducers: { clearAssignmentError: (state, action: any) => { const wId = action.payload; if (state.assignments[wId]) state.assignments[wId].error = null; } },
    extraReducers: (builder) => {
        builder.addCase(fetchAssignments.pending, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; if (!state.assignments[wId]) state.assignments[wId] = { items: [], pagination: {}, loading: false, error: null }; state.assignments[wId].loading = true; state.assignments[wId].error = null; });
        builder.addCase(fetchAssignments.fulfilled, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.assignments[wId] = { ...state.assignments[wId], items: action.payload.items, pagination: action.payload.pagination, loading: false, lastUpdated: Date.now() }; });
        builder.addCase(fetchAssignments.rejected, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.assignments[wId].loading = false; state.assignments[wId].error = action.payload; });

        [createAssignment, bulkAssign, updateAssignmentRole, setPrimaryAssignment, suspendAssignment, resumeAssignment, revokeAssignment].forEach((thunk: any) => {
            builder.addCase(thunk.pending, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; if (!state.assignment[`${wId}-form`]) state.assignment[`${wId}-form`] = { submitting: false, error: null }; state.assignment[`${wId}-form`].submitting = true; state.assignment[`${wId}-form`].error = null; });
            builder.addCase(thunk.fulfilled, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.assignment[`${wId}-form`].submitting = false; if (thunk === bulkAssign) return; if (state.assignments[wId] && state.assignments[wId].items) { const idx = state.assignments[wId].items.findIndex((a: any) => a.id === action.payload.id); if (idx !== -1) state.assignments[wId].items[idx] = action.payload; else state.assignments[wId].items.push(action.payload); } });
            builder.addCase(thunk.rejected, (state: any, action: any) => { const wId = action.meta.arg.warehouseId; state.assignment[`${wId}-form`].submitting = false; state.assignment[`${wId}-form`].error = action.payload; });
        });
    },
});

export const { clearAssignmentError } = assignmentSlice.actions;
export const assignmentReducer = assignmentSlice.reducer;