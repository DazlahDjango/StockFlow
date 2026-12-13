import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockCount } from "@/types/inventory";
import CountStatusBadge from "../common/CountStatusBadge";

interface CountTableProps {
    counts: StockCount[];
}

export const CountTable: FC<CountTableProps> = ({ counts }) => {
    return (
        <div className="inv-table-container">
            <table className="inv-table">
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Warehouse</th>
                        <th className="inv-text-right">Lines</th>
                        <th>Status</th>
                        <th className="inv-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {counts.map((count) => (
                        <tr key={count.id} className="inv-table-row">
                            <td className="inv-text-sm inv-text-secondary">
                                {new Date(count.opened_at).toLocaleDateString()}
                            </td>
                            <td className="inv-font-mono inv-text-sm">{count.warehouse}</td>
                            <td className="inv-text-right inv-font-medium">{count.lines.length}</td>
                            <td><CountStatusBadge status={count.status} /></td>
                            <td className="inv-text-right">
                                <Link to={`${count.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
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

export default CountTable;