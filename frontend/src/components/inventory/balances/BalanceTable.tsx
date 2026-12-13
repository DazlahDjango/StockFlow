import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockBalance } from "@/types/inventory";
import AvailabilityBadge from "../common/AvailabilityBadge";
import QuantityDisplay from "../common/QuantityDisplay";

interface BalanceTableProps {
    balances: StockBalance[];
}

export const BalanceTable: FC<BalanceTableProps> = ({ balances }) => {
    return (
        <div className="inv-table-container">
            <table className="inv-table">
                <thead>
                    <tr>
                        <th>Product</th>
                        <th>Warehouse</th>
                        <th className="inv-text-right">On Hand</th>
                        <th className="inv-text-right">Reserved</th>
                        <th className="inv-text-right">Available</th>
                        <th>Status</th>
                        <th className="inv-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {balances.map((balance) => (
                        <tr key={balance.id} className="inv-table-row">
                            <td className="inv-font-medium">{balance.product}</td>
                            <td className="inv-text-secondary">{balance.warehouse}</td>
                            <td className="inv-text-right">
                                <QuantityDisplay quantity={balance.quantity_on_hand} />
                            </td>
                            <td className="inv-text-right">
                                <QuantityDisplay quantity={balance.quantity_reserved} direction="out" />
                            </td>
                            <td className="inv-text-right inv-font-medium">{balance.available}</td>
                            <td>
                                <AvailabilityBadge available={balance.available} />
                            </td>
                            <td className="inv-text-right">
                                <Link to={`${balance.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
                                    Details
                                </Link>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default BalanceTable;