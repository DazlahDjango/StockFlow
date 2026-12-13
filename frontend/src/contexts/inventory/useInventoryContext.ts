import { useContext } from "react";
import { InventoryContext, type InventoryContextType } from "./InventoryContext";

export const useInventoryContext = (): InventoryContextType => {
    const context = useContext(InventoryContext);
    if (context === undefined) {
        throw new Error("useInventoryContext must be used within an InventoryProvider");
    }
    return context;
};