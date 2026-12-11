// frontend/src/components/sales/returns/ReturnReasonPicker.tsx

import { SalesFormField } from "../common";
import type { ReturnReason } from "@/types/sales";

interface ReturnReasonPickerProps {
    value: ReturnReason | "";
    onChange: (value: ReturnReason) => void;
}

export const ReturnReasonPicker = ({ value, onChange }: ReturnReasonPickerProps) => {
    return (
        <SalesFormField label="Reason for Return" required>
            <select className="sls-select" value={value} onChange={(e) => onChange(e.target.value as ReturnReason)} required>
                <option value="" disabled>Select a reason...</option>
                <option value="damaged">Damaged</option>
                <option value="defective">Defective</option>
                <option value="wrong_item">Wrong Item</option>
                <option value="not_as_described">Not as Described</option>
                <option value="customer_changed_mind">Customer Changed Mind</option>
                <option value="late_delivery">Late Delivery</option>
                <option value="quality_issue">Quality Issue</option>
                <option value="over_shipped">Over Shipped</option>
                <option value="other">Other</option>
            </select>
        </SalesFormField>
    );
};

export default ReturnReasonPicker;