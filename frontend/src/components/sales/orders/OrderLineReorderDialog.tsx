// frontend/src/components/sales/orders/OrderLineReorderDialog.tsx

import { useState } from "react";
import { ArrowUp, ArrowDown } from "lucide-react";
import { SalesDrawer } from "../common";
import { useOrderLines } from "@/hooks/sales";
import type { SalesOrderLineListItem } from "@/types/sales";

interface OrderLineReorderDialogProps {
    tenantSlug: string;
    orderId: string;
    lines: SalesOrderLineListItem[];
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const OrderLineReorderDialog = ({ tenantSlug, orderId, lines, isOpen, onClose, onSuccess }: OrderLineReorderDialogProps) => {
    const { reorder } = useOrderLines(tenantSlug);
    const [items, setItems] = useState<SalesOrderLineListItem[]>(lines);
    const [isLoading, setIsLoading] = useState(false);

    const moveItem = (index: number, target: number) => {
        if (target < 0 || target >= items.length) return;
        const newItems = [...items];
        const current = newItems[index];
        const swap = newItems[target];
        if (!current || !swap) return;
        newItems[index] = swap;
        newItems[target] = current;
        setItems(newItems);
    };

    const moveUp = (index: number) => moveItem(index, index - 1);
    const moveDown = (index: number) => moveItem(index, index + 1);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await reorder({ order_id: orderId, line_ids: items.map((i) => i.id) });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesDrawer isOpen={isOpen} onClose={onClose} title="Reorder Lines" footer={
            <div className="sls-flex sls-justify-end sls-gap-2">
                <button className="sls-btn sls-btn-secondary" onClick={onClose} disabled={isLoading}>Cancel</button>
                <button className="sls-btn sls-btn-primary" onClick={handleSubmit} disabled={isLoading}>Save Order</button>
            </div>
        }>
            <div className="sls-flex-col sls-gap-2">
                {items.map((line, index) => (
                    <div key={line.id} className="sls-flex sls-items-center sls-justify-between sls-p-2 sls-bg-elevated sls-rounded">
                        <span>{line.product_name} ({line.sku})</span>
                        <div className="sls-flex sls-gap-1">
                            <button className="sls-icon-btn" onClick={() => moveUp(index)} disabled={index === 0}><ArrowUp size={14} /></button>
                            <button className="sls-icon-btn" onClick={() => moveDown(index)} disabled={index === items.length - 1}><ArrowDown size={14} /></button>
                        </div>
                    </div>
                ))}
            </div>
        </SalesDrawer>
    );
};

export default OrderLineReorderDialog;