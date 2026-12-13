import { type FC } from "react";
import { useBalances, useMovements, useReconciliation } from "@/hooks/inventory";
import { Package, Activity, ShieldCheck, ShieldAlert, ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";
import QuantityDisplay from "../common/QuantityDisplay";
import MovementDirectionBadge from "../common/MovementDirectionBadge";

interface InventoryDashboardProps {
    tenantSlug: string;
}

export const InventoryDashboard: FC<InventoryDashboardProps> = ({ tenantSlug }) => {
    const { withStock: lowStockBalances, loading: balancesLoading } = useBalances(tenantSlug);
    const { movements, loading: movementsLoading } = useMovements(tenantSlug, { limit: 5 });
    const { report, hasViolations, loading: reconLoading } = useReconciliation(tenantSlug, true);

    return (
        <div className="inv-dashboard inv-flex inv-flex-col inv-gap-6">
            <div className="inv-flex inv-justify-between inv-items-end">
                <div>
                    <h1 className="inv-heading-1">Inventory Overview</h1>
                    <p className="inv-text-secondary">Monitor stock health, recent activity, and ledger integrity.</p>
                </div>
                <div className="inv-flex inv-gap-2">
                    <Link to={`/t/${tenantSlug}/inventory/reconciliation`} className="inv-btn inv-btn-secondary">
                        System Health
                    </Link>
                    <Link to={`/t/${tenantSlug}/inventory/movements`} className="inv-btn inv-btn-primary">
                        Record Movement
                    </Link>
                </div>
            </div>

            <div className="inv-grid-4">
                <div className="inv-card inv-flex inv-items-center inv-gap-4">
                    <div className="inv-p-3 inv-bg-surface-elevated inv-rounded-full inv-text-primary">
                        <Package size={24} />
                    </div>
                    <div>
                        <div className="inv-text-sm inv-text-secondary">Tracked Balances</div>
                        <div className="inv-heading-3">{lowStockBalances.length}</div>
                    </div>
                </div>
                <div className="inv-card inv-flex inv-items-center inv-gap-4">
                    <div className="inv-p-3 inv-bg-surface-elevated inv-rounded-full inv-text-success">
                        <Activity size={24} />
                    </div>
                    <div>
                        <div className="inv-text-sm inv-text-secondary">Recent Movements</div>
                        <div className="inv-heading-3">{movements.length}</div>
                    </div>
                </div>
                <div className={`inv-card inv-flex inv-items-center inv-gap-4 ${hasViolations ? "inv-border-warning" : "inv-border-success"}`}>
                    <div className={`inv-p-3 inv-bg-surface-elevated inv-rounded-full ${hasViolations ? "inv-text-warning" : "inv-text-success"}`}>
                        {hasViolations ? <ShieldAlert size={24} /> : <ShieldCheck size={24} />}
                    </div>
                    <div>
                        <div className="inv-text-sm inv-text-secondary">Ledger Status</div>
                        <div className="inv-heading-3">{hasViolations ? "Action Required" : "Healthy"}</div>
                    </div>
                </div>
            </div>

            <div className="inv-grid-2">
                <div className="inv-card">
                    <div className="inv-flex inv-justify-between inv-items-center inv-mb-4">
                        <h3 className="inv-card-title">Recent Activity</h3>
                        <Link to={`/t/${tenantSlug}/inventory/movements`} className="inv-text-sm inv-text-primary inv-flex inv-items-center inv-gap-1">
                            View All <ArrowRight size={14} />
                        </Link>
                    </div>
                    <div className="inv-flex inv-flex-col inv-gap-2">
                        {movementsLoading ? (
                            <div className="inv-text-muted">Loading activity...</div>
                        ) : movements.length === 0 ? (
                            <div className="inv-text-muted">No recent movements.</div>
                        ) : (
                            movements.map(m => (
                                <div key={m.id} className="inv-flex inv-justify-between inv-items-center inv-p-3 inv-bg-surface-elevated inv-rounded-md">
                                    <div>
                                        <div className="inv-flex inv-items-center inv-gap-2">
                                            <MovementDirectionBadge direction={m.direction} />
                                            <span className="inv-text-sm inv-font-medium">{m.movement_type}</span>
                                        </div>
                                        <div className="inv-text-xs inv-text-muted inv-mt-1">
                                            {new Date(m.occurred_at).toLocaleString()}
                                        </div>
                                    </div>
                                    <QuantityDisplay quantity={m.quantity} direction={m.direction} />
                                </div>
                            ))
                        )}
                    </div>
                </div>

                <div className="inv-card">
                    <div className="inv-flex inv-justify-between inv-items-center inv-mb-4">
                        <h3 className="inv-card-title">Low Stock Alerts</h3>
                        <Link to={`/t/${tenantSlug}/inventory/balances`} className="inv-text-sm inv-text-primary inv-flex inv-items-center inv-gap-1">
                            View All <ArrowRight size={14} />
                        </Link>
                    </div>
                    <div className="inv-flex inv-flex-col inv-gap-2">
                        {balancesLoading ? (
                            <div className="inv-text-muted">Loading balances...</div>
                        ) : lowStockBalances.length === 0 ? (
                            <div className="inv-text-muted">All stock levels are healthy.</div>
                        ) : (
                            lowStockBalances.slice(0, 5).map(b => (
                                <div key={b.id} className="inv-flex inv-justify-between inv-items-center inv-p-3 inv-bg-surface-elevated inv-rounded-md">
                                    <div>
                                        <div className="inv-text-sm inv-font-medium">{b.product}</div>
                                        <div className="inv-text-xs inv-text-muted inv-mt-1">Warehouse: {b.warehouse}</div>
                                    </div>
                                    <div className="inv-text-right">
                                        <div className="inv-text-xs inv-text-muted">Available</div>
                                        <div className="inv-font-medium inv-text-danger">{b.available}</div>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default InventoryDashboard;