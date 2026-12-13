import { type FC } from "react";
import type { StockCount } from "@/types/inventory";
import CountCard from "./CountCard";
import CountTable from "./CountTable";
import InventoryEmptyState from "../common/InventoryEmptyState";

interface CountListProps {
    counts: StockCount[];
    viewMode: "table" | "card";
    loading: boolean;
}

export const CountList: FC<CountListProps> = ({ counts, viewMode, loading }) => {
    if (loading) {
        return <div className="inv-loading-state">Loading count sessions...</div>;
    }

    if (counts.length === 0) {
        return <InventoryEmptyState title="No count sessions found" description="There are no stock counts matching your criteria." />;
    }

    if (viewMode === "table") {
        return <CountTable counts={counts} />;
    }

    return (
        <div className="inv-grid-cards">
            {counts.map((count) => (
                <CountCard key={count.id} count={count} />
            ))}
        </div>
    );
};

export default CountList;