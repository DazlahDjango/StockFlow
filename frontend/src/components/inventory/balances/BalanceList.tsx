import { type FC } from "react";
import type { StockBalance } from "@/types/inventory";
import BalanceCard from "./BalanceCard";
import BalanceTable from "./BalanceTable";
import InventoryEmptyState from "../common/InventoryEmptyState";

interface BalanceListProps {
    balances: StockBalance[];
    viewMode: "table" | "card";
    loading: boolean;
}

export const BalanceList: FC<BalanceListProps> = ({ balances, viewMode, loading }) => {
    if (loading) {
        return <div className="inv-loading-state">Loading stock balances...</div>;
    }

    if (balances.length === 0) {
        return <InventoryEmptyState title="No balances found" description="There are no stock balances matching your criteria." />;
    }

    if (viewMode === "table") {
        return <BalanceTable balances={balances} />;
    }

    return (
        <div className="inv-grid-cards">
            {balances.map((balance) => (
                <BalanceCard key={balance.id} balance={balance} />
            ))}
        </div>
    );
};

export default BalanceList;