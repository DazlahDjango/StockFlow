// frontend/src/components/reporting/dashboard/StockByLocationMap.tsx

import { MapPin } from "lucide-react";

export interface StockByLocationMapProps {
    className?: string;
    warehouses?: Array<{ id: string; name: string; share?: number }>;
}

const StockByLocationMap = ({ className = "", warehouses = [] }: StockByLocationMapProps) => (
    <div className={`rpt-stock-map rpt-stock-map--placeholder ${className}`.trim()} aria-label="Stock by location map">
        <div className="rpt-stock-map__canvas">
            <MapPin size={28} />
            <p className="rpt-stock-map__title">Map coming soon</p>
            <p className="rpt-stock-map__hint">
                {warehouses.length > 0
                    ? `${warehouses.length} warehouse location${warehouses.length === 1 ? "" : "s"} in scope`
                    : "Warehouse geolocation has not been configured."}
            </p>
        </div>
    </div>
);

export default StockByLocationMap;