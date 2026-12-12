import { useNavigate } from "react-router-dom";
import { Plus, ShoppingCart, Truck, RotateCcw, ListChecks } from "lucide-react";
import { useApprovals, useGoodsReceipts, useProcurementScope, usePurchaseOrders, usePurchaseRequests, useSequences } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import { ProcurementEmptyState } from "@/components/procurement/common";

export const ProcurementDashboardPage = () => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { items: requests, loading: requestsLoading } = usePurchaseRequests();
    const { items: orders, loading: ordersLoading } = usePurchaseOrders();
    const { items: receipts, loading: receiptsLoading } = useGoodsReceipts();
    const { items: approvals, loading: approvalsLoading, summary: approvalSummary } = useApprovals();
    const { items: sequences } = useSequences();

    if (!isReady) {
        return null;
    }

    const isLoading = requestsLoading || ordersLoading || receiptsLoading || approvalsLoading;
    const base = `/t/${tenantSlug}/procurement`;

    return (
        <section className="proc-page">
            <header className="proc-page__header">
                <div>
                    <h1 className="proc-page__title">Procurement</h1>
                    <p className="proc-page__subtitle">Requests, orders, receipts and approvals in one workspace.</p>
                </div>
            </header>

            <div className="proc-dashboard__kpis">
                <button type="button" className="proc-kpi" onClick={() => navigate(`${base}/requests`)}>
                    <span className="proc-kpi__label">Purchase requests</span>
                    <span className="proc-kpi__value">{requests.length}</span>
                    <span className="proc-kpi__meta">{requests.filter((r) => r.status === "draft").length} draft</span>
                </button>
                <button type="button" className="proc-kpi" onClick={() => navigate(`${base}/orders`)}>
                    <span className="proc-kpi__label">Purchase orders</span>
                    <span className="proc-kpi__value">{orders.length}</span>
                    <span className="proc-kpi__meta">{orders.filter((o) => o.status === "pending_approval").length} pending approval</span>
                </button>
                <button type="button" className="proc-kpi" onClick={() => navigate(`${base}/receipts`)}>
                    <span className="proc-kpi__label">Goods receipts</span>
                    <span className="proc-kpi__value">{receipts.length}</span>
                    <span className="proc-kpi__meta">{receipts.filter((r) => r.status === "draft").length} draft</span>
                </button>
                <button type="button" className="proc-kpi" onClick={() => navigate(`${base}/approvals`)}>
                    <span className="proc-kpi__label">Pending approvals</span>
                    <span className="proc-kpi__value">{approvalSummary.pending}</span>
                    <span className="proc-kpi__meta">{approvalSummary.approved + approvalSummary.rejected} decided</span>
                </button>
            </div>

            <section className="proc-dashboard__panel">
                <header className="proc-dashboard__panel-header">
                    <h2 className="proc-dashboard__panel-title">Quick actions</h2>
                </header>
                <div className="proc-dashboard__actions">
                    <button type="button" className="proc-action" onClick={() => navigate(`${base}/requests/new`)}>
                        <Plus size={16} />
                        <span>New purchase request</span>
                    </button>
                    <button type="button" className="proc-action" onClick={() => navigate(`${base}/orders/new`)}>
                        <ShoppingCart size={16} />
                        <span>New purchase order</span>
                    </button>
                    <button type="button" className="proc-action" onClick={() => navigate(`${base}/receipts/new`)}>
                        <Truck size={16} />
                        <span>New goods receipt</span>
                    </button>
                    <button type="button" className="proc-action" onClick={() => navigate(`${base}/supplier-references`)}>
                        <RotateCcw size={16} />
                        <span>Supplier references</span>
                    </button>
                    <button type="button" className="proc-action" onClick={() => navigate(`${base}/approvals`)}>
                        <ListChecks size={16} />
                        <span>Approval queue</span>
                    </button>
                </div>
            </section>

            <section className="proc-dashboard__panel">
                <header className="proc-dashboard__panel-header">
                    <h2 className="proc-dashboard__panel-title">Pending approvals</h2>
                    <button type="button" className="proc-btn proc-btn--ghost" onClick={() => navigate(`${base}/approvals`)}>View all</button>
                </header>
                {isLoading ? (
                    <div className="proc-dashboard__loading">Loading approvals...</div>
                ) : approvals.length === 0 ? (
                    <ProcurementEmptyState title="No approvals pending" description="All caught up." />
                ) : (
                    <ul className="proc-dashboard__list">
                        {approvals.slice(0, 5).map((approval) => (
                            <li key={approval.id} className="proc-dashboard__list-item">
                                <button type="button" className="proc-dashboard__list-button" onClick={() => navigate(`${base}/approvals/${approval.id}`)}>
                                    <span>{approval.target_type === "purchase_order" ? "Purchase order" : "Purchase request"}</span>
                                    <code className="proc-reference-cell__code">{approval.target_id}</code>
                                </button>
                            </li>
                        ))}
                    </ul>
                )}
            </section>

            <section className="proc-dashboard__panel">
                <header className="proc-dashboard__panel-header">
                    <h2 className="proc-dashboard__panel-title">Sequence health</h2>
                    <button type="button" className="proc-btn proc-btn--ghost" onClick={() => navigate(`${base}/sequences`)}>Configure</button>
                </header>
                {sequences.length === 0 ? (
                    <ProcurementEmptyState title="No sequences configured" description="Sequences control reference numbering." />
                ) : (
                    <ul className="proc-dashboard__list">
                        {sequences.slice(0, 5).map((sequence) => (
                            <li key={sequence.id} className="proc-dashboard__list-item">
                                <button type="button" className="proc-dashboard__list-button" onClick={() => navigate(`${base}/sequences/${sequence.id}`)}>
                                    <span>{sequence.name}</span>
                                    <code className="proc-reference-cell__code">{sequence.prefix}-{String(sequence.next_value).padStart(sequence.padding, "0")}</code>
                                </button>
                            </li>
                        ))}
                    </ul>
                )}
            </section>
        </section>
    );
};

export default ProcurementDashboardPage;