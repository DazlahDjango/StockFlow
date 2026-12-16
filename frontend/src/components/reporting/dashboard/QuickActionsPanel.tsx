// frontend/src/components/reporting/dashboard/QuickActionsPanel.tsx

import ReportPanel from "../common/ReportPanel";
import QuickActionButton from "./QuickActionButton";
import { Plus, ShoppingCart, ArrowLeftRight, Warehouse, FileText } from "lucide-react";

export interface QuickActionsPanelProps {
    onAddProduct?: () => void;
    onCreatePurchaseOrder?: () => void;
    onStockTransfer?: () => void;
    onAddWarehouse?: () => void;
    onGenerateReport?: () => void;
    className?: string;
}

const QuickActionsPanel = ({ onAddProduct, onCreatePurchaseOrder, onStockTransfer, onAddWarehouse, onGenerateReport, className = "" }: QuickActionsPanelProps) => {
    const actions = [
        { label: "Add product", description: "Create a product record", icon: <Plus size={16} />, onClick: onAddProduct },
        { label: "Create purchase order", description: "Order from a supplier", icon: <ShoppingCart size={16} />, onClick: onCreatePurchaseOrder },
        { label: "Stock transfer", description: "Move stock between warehouses", icon: <ArrowLeftRight size={16} />, onClick: onStockTransfer },
        { label: "Add warehouse", description: "Create a new location", icon: <Warehouse size={16} />, onClick: onAddWarehouse },
        { label: "Generate report", description: "Export or run a report", icon: <FileText size={16} />, onClick: onGenerateReport },
    ].filter((action) => typeof action.onClick === "function");

    return (
        <ReportPanel
            title="Quick actions"
            subtitle="Common tasks"
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            {actions.length === 0 ? (
                <p className="rpt-quick-actions__empty">No actions available for your permissions.</p>
            ) : (
                <div className="rpt-quick-actions">
                    {actions.map((action) => (
                        <QuickActionButton
                            key={action.label}
                            label={action.label}
                            description={action.description}
                            icon={action.icon}
                            onClick={action.onClick as () => void}
                        />
                    ))}
                </div>
            )}
        </ReportPanel>
    );
};

export default QuickActionsPanel;