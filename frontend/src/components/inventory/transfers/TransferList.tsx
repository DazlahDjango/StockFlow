import { type FC } from "react";
import type { StockTransfer } from "@/types/inventory";
import TransferCard from "./TransferCard";
import TransferTable from "./TransferTable";
import InventoryEmptyState from "../common/InventoryEmptyState";

interface TransferListProps {
    transfers: StockTransfer[];
    viewMode: "table" | "card";
    loading: boolean;
}

export const TransferList: FC<TransferListProps> = ({ transfers, viewMode, loading }) => {
    if (loading) {
        return <div className="inv-loading-state">Loading transfers...</div>;
    }

    if (transfers.length === 0) {
        return <InventoryEmptyState title="No transfers found" description="There are no stock transfers matching your criteria." />;
    }

    if (viewMode === "table") {
        return <TransferTable transfers={transfers} />;
    }

    return (
        <div className="inv-grid-cards">
            {transfers.map((transfer) => (
                <TransferCard key={transfer.id} transfer={transfer} />
            ))}
        </div>
    );
};

export default TransferList;