import { type FC, useState } from "react";
import { useAvailability } from "@/hooks/inventory";
import { Search, Loader2 } from "lucide-react";

interface StockLookupWidgetProps {
    tenantSlug: string;
}

export const StockLookupWidget: FC<StockLookupWidgetProps> = ({ tenantSlug }) => {
    const [productId, setProductId] = useState("");
    const [warehouseId, setWarehouseId] = useState("");
    const [searchEnabled, setSearchEnabled] = useState(false);

    const filters = { product: productId, warehouse: warehouseId };
    const { availability, loading, error } = useAvailability(tenantSlug, searchEnabled ? filters : { product: "", warehouse: "" });

    const handleSearch = (e: React.FormEvent) => {
        e.preventDefault();
        if (productId) {
            setSearchEnabled(true);
        }
    };

    return (
        <div className="inv-card inv-lookup-widget">
            <div className="inv-card-header">
                <h3 className="inv-card-title">Quick Stock Lookup</h3>
            </div>
            <div className="inv-card-body inv-mt-4">
                <form onSubmit={handleSearch} className="inv-flex inv-gap-2 inv-mb-4">
                    <input
                        type="text"
                        className="inv-input inv-flex-1"
                        placeholder="Product ID (required)"
                        value={productId}
                        onChange={(e) => {
                            setProductId(e.target.value);
                            setSearchEnabled(false);
                        }}
                        required
                    />
                    <input
                        type="text"
                        className="inv-input inv-flex-1"
                        placeholder="Warehouse ID (optional)"
                        value={warehouseId}
                        onChange={(e) => {
                            setWarehouseId(e.target.value);
                            setSearchEnabled(false);
                        }}
                    />
                    <button type="submit" className="inv-btn inv-btn-primary" disabled={!productId || loading}>
                        {loading ? <Loader2 className="inv-spin" size={16} /> : <Search size={16} />}
                    </button>
                </form>

                {error && <div className="inv-alert inv-alert-danger inv-mt-2">{error.message}</div>}

                {searchEnabled && availability && (
                    <div className="inv-grid-2 inv-gap-4 inv-mt-4 inv-bg-surface-elevated inv-p-4 inv-rounded-md">
                        <div>
                            <div className="inv-text-xs inv-text-muted">On Hand</div>
                            <div className="inv-font-medium">{availability.on_hand}</div>
                        </div>
                        <div>
                            <div className="inv-text-xs inv-text-muted">Reserved</div>
                            <div className="inv-font-medium inv-text-warning">{availability.reserved}</div>
                        </div>
                        <div>
                            <div className="inv-text-xs inv-text-muted">Available</div>
                            <div className="inv-font-medium inv-text-success">{availability.available}</div>
                        </div>
                        <div>
                            <div className="inv-text-xs inv-text-muted">Incoming</div>
                            <div className="inv-font-medium inv-text-info">{availability.incoming}</div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default StockLookupWidget;