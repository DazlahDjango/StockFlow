import type { GoodsReceipt } from "@/types/procurement";
import { formatDecimal } from "@/utils/procurement";

interface GoodsReceiptReconciliationPanelProps {
    receipt: GoodsReceipt;
}

export const GoodsReceiptReconciliationPanel = ({ receipt }: GoodsReceiptReconciliationPanelProps) => {
    const totals = receipt.lines.reduce(
        (acc, line) => {
            const quantity = Number(line.quantity || 0);
            if (line.status === "posted") {
                acc.posted += quantity;
            } else if (line.status === "cancelled") {
                acc.cancelled += quantity;
            } else if (line.status === "reversed") {
                acc.reversed += quantity;
            } else {
                acc.draft += quantity;
            }
            return acc;
        },
        { posted: 0, cancelled: 0, reversed: 0, draft: 0 },
    );

    return (
        <section className="proc-reconciliation">
            <header className="proc-reconciliation__header">
                <h3 className="proc-reconciliation__title">Reconciliation</h3>
            </header>
            <div className="proc-reconciliation__grid">
                <div className="proc-reconciliation__item proc-reconciliation__item--posted">
                    <span className="proc-reconciliation__label">Posted</span>
                    <span className="proc-reconciliation__value">{formatDecimal(totals.posted, 4)}</span>
                </div>
                <div className="proc-reconciliation__item proc-reconciliation__item--draft">
                    <span className="proc-reconciliation__label">Draft</span>
                    <span className="proc-reconciliation__value">{formatDecimal(totals.draft, 4)}</span>
                </div>
                <div className="proc-reconciliation__item proc-reconciliation__item--cancelled">
                    <span className="proc-reconciliation__label">Cancelled</span>
                    <span className="proc-reconciliation__value">{formatDecimal(totals.cancelled, 4)}</span>
                </div>
                <div className="proc-reconciliation__item proc-reconciliation__item--reversed">
                    <span className="proc-reconciliation__label">Reversed</span>
                    <span className="proc-reconciliation__value">{formatDecimal(totals.reversed, 4)}</span>
                </div>
            </div>
        </section>
    );
};

export default GoodsReceiptReconciliationPanel;