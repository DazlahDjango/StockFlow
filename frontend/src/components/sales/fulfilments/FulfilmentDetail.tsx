// frontend/src/components/sales/fulfilments/FulfilmentDetail.tsx

import { SalesPageHeader, SalesStatusTag, QuantityText } from "../common";
import { FulfilmentPickPanel } from "./FulfilmentPickPanel";
import { FulfilmentPackPanel } from "./FulfilmentPackPanel";
import { describeFulfilmentStatus } from "@/utils/sales";
import type { Fulfilment } from "@/types/sales";

interface FulfilmentDetailProps {
    fulfilment: Fulfilment;
    onBack: () => void;
    onRefresh: () => void;
}

export const FulfilmentDetail = ({ fulfilment, onBack, onRefresh }: FulfilmentDetailProps) => {
    return (
        <div className="sls-fulfilment-detail">
            <SalesPageHeader
                title={fulfilment.fulfilment_number}
                description={`Order: ${fulfilment.order_id}`}
                breadcrumbs={<button onClick={onBack} className="sls-btn-text">← Back to Fulfilments</button>}
            />

            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <div className="sls-card">
                    <h3 className="sls-card-title">Fulfilment Info</h3>
                    <div className="sls-detail-list">
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Status</span>
                            <SalesStatusTag descriptor={describeFulfilmentStatus(fulfilment.status)} />
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Quantity Required</span>
                            <QuantityText value={fulfilment.quantity_required} />
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Quantity Fulfilled</span>
                            <QuantityText value={fulfilment.quantity_fulfilled} variant="positive" />
                        </div>
                    </div>
                </div>

                <div className="sls-flex-col sls-gap-4">
                    {["pending", "picking", "picked"].includes(fulfilment.status) && (
                        <FulfilmentPickPanel fulfilment={fulfilment} onRefresh={onRefresh} />
                    )}
                    {["picked", "packing", "packed"].includes(fulfilment.status) && (
                        <FulfilmentPackPanel fulfilment={fulfilment} onRefresh={onRefresh} />
                    )}
                </div>
            </div>
        </div>
    );
};

export default FulfilmentDetail;