// frontend/src/components/suppliers/suppliers/SupplierCapabilityManager.tsx

import { SupplierCapabilityChips } from "../common";
import { LuPlus } from "react-icons/lu";

interface SupplierCapabilityManagerProps {
    capabilities: string[];
    onAdd: (cap: string) => void;
    onRemove: (cap: string) => void;
    isUpdating?: boolean;
}

const AVAILABLE_CAPABILITIES = ["import", "export", "dropship", "consignment", "partial_delivery", "returns", "custom_packaging"];

const SupplierCapabilityManager = ({ capabilities, onAdd, isUpdating }: SupplierCapabilityManagerProps) => {
    return (
        <div className="sup-capability-manager">
            <SupplierCapabilityChips capabilities={capabilities} maxVisible={10} />

            <div className="sup-mt-4">
                <h4 className="sup-text-sm sup-text-muted sup-mb-2">Available Capabilities</h4>
                <div className="sup-flex-wrap sup-gap-2">
                    {AVAILABLE_CAPABILITIES.filter(c => !capabilities.includes(c)).map(cap => (
                        <button
                            key={cap}
                            type="button"
                            className="sup-chip sup-chip--interactive"
                            onClick={() => onAdd(cap)}
                            disabled={isUpdating}
                        >
                            <LuPlus size={12} /> {cap.replace("_", " ")}
                        </button>
                    ))}
                </div>
            </div>
        </div>
    );
};

export default SupplierCapabilityManager;