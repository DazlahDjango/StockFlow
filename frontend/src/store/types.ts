import type { ThunkDispatch, UnknownAction } from "@reduxjs/toolkit";
import type { rootReducer } from "./rootReducer";
import type { AccountsState } from "./accounts";

export type RootState = ReturnType<typeof rootReducer>;
export type AppDispatch = ThunkDispatch<RootState, unknown, UnknownAction>;