// frontend/src/store/reporting/index.ts

import { combineReducers } from "@reduxjs/toolkit";
import {
    dashboardReducer,
    detailReducer,
    executionReducer,
    exportReducer,
    savedReportReducer,
} from "./slices";

export const reportingReducer = combineReducers({
    dashboard: dashboardReducer,
    detail: detailReducer,
    execution: executionReducer,
    exports: exportReducer,
    savedReports: savedReportReducer,
});

export { reportingMiddleware } from "./middleware";
export type { ReportingState } from "./types";
export * from "./slices";
export * from "./selectors";