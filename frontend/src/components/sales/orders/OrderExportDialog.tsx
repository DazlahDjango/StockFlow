// frontend/src/components/sales/orders/OrderExportDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useOrders } from "@/hooks/sales";

interface OrderExportDialogProps {
    tenantSlug: string;
    filters: Record<string, unknown>;
    isOpen: boolean;
    onClose: () => void;
}

export const OrderExportDialog = ({ tenantSlug, filters, isOpen, onClose }: OrderExportDialogProps) => {
    const { exportDataCsv } = useOrders(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleExport = async () => {
        setIsLoading(true);
        try {
            const data = await exportDataCsv(filters);
            if (data) {
                const csvContent = "data:text/csv;charset=utf-8," + data.rows.map(e => Object.values(e).join(",")).join("\n");
                const encodedUri = encodeURI(csvContent);
                const link = document.createElement("a");
                link.setAttribute("href", encodedUri);
                link.setAttribute("download", "orders_export.csv");
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
            }
            onClose();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <SalesConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={handleExport}
            title="Export Orders"
            description="This will export the current filtered view of orders to a CSV file."
            confirmLabel="Download CSV"
            variant="primary"
            isLoading={isLoading}
        />
    );
};

export default OrderExportDialog;