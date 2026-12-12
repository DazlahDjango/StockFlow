import { useContext } from "react";
import { ProcurementContext, type ProcurementContextValue } from "./ProcurementContext";

export const useProcurementContext = (): ProcurementContextValue => {
    const context = useContext(ProcurementContext);
    if (!context) {
        throw new Error("useProcurementContext must be used within a ProcurementProvider.");
    }
    return context;
};