import { type FC } from "react";
import type { StockAdjustment } from "@/types/inventory";
import AdjustmentCard from "./AdjustmentCard";
import AdjustmentTable from "./AdjustmentTable";
import InventoryEmptyState from "../common/InventoryEmptyState";

interface AdjustmentListProps {
    adjustments: StockAdjustment[];
    viewMode: "table" | "card";
    loading: boolean;
}

export const AdjustmentList: FC<AdjustmentListProps> = ({ adjustments, viewMode, loading }) => {
    if (loading) {
        return <div className="inv-loading-state">Loading adjustments...</div>;
    }

    if (adjustments.length === 0) {
        return <InventoryEmptyState title="No adjustments found" description="There are no stock adjustments matching your criteria." />;
    }

    if (viewMode === "table") {
        return <AdjustmentTable adjustments={adjustments} />;
    }

    return (
        <div className="inv-grid-cards">
            {adjustments.map((adjustment) => (
                <AdjustmentCard key={adjustment.id} adjustment={adjustment} />
            ))}
        </div>
    );
};

export default AdjustmentList;