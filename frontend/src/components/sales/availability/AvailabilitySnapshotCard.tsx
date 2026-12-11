// frontend/src/components/sales/availability/AvailabilitySnapshotCard.tsx

import { Package, MapPin, AlertCircle, CheckCircle2 } from "lucide-react";
import { QuantityText, SalesLoadingIndicator, SalesEmptyState } from "../common";
import type { AvailabilitySnapshot } from "@/types/sales";

interface AvailabilitySnapshotCardProps {
    snapshot: AvailabilitySnapshot | null;
    isLoading?: boolean;
    productName?: string;
}

export const AvailabilitySnapshotCard = ({ snapshot, isLoading, productName }: AvailabilitySnapshotCardProps) => {
    if (isLoading) return <div className="sls-card sls-p-4"><SalesLoadingIndicator label="Fetching availability..." /></div>;
    if (!snapshot) return <SalesEmptyState title="No Snapshot" description="Search for a product to view its availability." />;

    const available = parseFloat(snapshot.available_quantity) > 0;

    return (
        <div className="sls-card sls-availability-snapshot">
            <div className="sls-card-header">
                <div className="sls-card-title-group">
                    <h3 className="sls-card-title">{productName || "Product Availability"}</h3>
                    <span className="sls-card-subtitle">ID: {snapshot.product_id}</span>
                </div>
                {available ? <CheckCircle2 className="sls-text-success" size={20} /> : <AlertCircle className="sls-text-danger" size={20} />}
            </div>
            <div className="sls-card-body">
                {snapshot.warehouse_id && (
                    <div className="sls-card-row">
                        <MapPin size={14} className="sls-icon-muted" />
                        <span>Warehouse: {snapshot.warehouse_id}</span>
                    </div>
                )}
                <div className="sls-card-row">
                    <Package size={14} className="sls-icon-muted" />
                    <span>On Hand: <QuantityText value={snapshot.on_hand} /></span>
                </div>
                <div className="sls-card-row">
                    <span className="sls-text-muted sls-text-sm">Reserved:</span>
                    <QuantityText value={snapshot.inventory_reserved || 0} variant="negative" />
                </div>
                <div className="sls-card-row sls-mt-2 sls-pt-2 sls-border-t">
                    <span className="sls-font-medium">Available to Sell:</span>
                    <QuantityText value={snapshot.available_quantity} variant={available ? "positive" : "negative"} className="sls-font-bold sls-text-lg" />
                </div>
            </div>
        </div>
    );
};

export default AvailabilitySnapshotCard;