// frontend/src/components/sales/availability/AvailabilityTable.tsx

import { QuantityText, SalesTableShell } from "../common";
import type { AvailabilitySnapshot } from "@/types/sales";

interface AvailabilityTableProps {
    data: Record<string, AvailabilitySnapshot>;
    isLoading: boolean;
}

export const AvailabilityTable = ({ data, isLoading }: AvailabilityTableProps) => {
    const header = (
        <tr>
            <th>Product ID</th>
            <th className="sls-text-right">On Hand</th>
            <th className="sls-text-right">Reserved</th>
            <th className="sls-text-right">Available</th>
        </tr>
    );

    const rows = Object.entries(data);

    return (
        <SalesTableShell isLoading={isLoading} isEmpty={rows.length === 0} header={<table className="sls-table"><thead>{header}</thead></table>}>
            <table className="sls-table">
                <thead>{header}</thead>
                <tbody>
                    {rows.map(([id, snap]) => (
                        <tr key={id} className="sls-table-row">
                            <td>{id}</td>
                            <td className="sls-text-right"><QuantityText value={snap.on_hand} /></td>
                            <td className="sls-text-right"><QuantityText value={snap.inventory_reserved || 0} variant="negative" /></td>
                            <td className="sls-text-right"><QuantityText value={snap.available_quantity} variant="positive" className="sls-font-bold" /></td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </SalesTableShell>
    );
};

export default AvailabilityTable;