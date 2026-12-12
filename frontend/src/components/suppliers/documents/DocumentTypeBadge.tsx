// frontend/src/components/suppliers/documents/DocumentTypeBadge.tsx

import type { SupplierDocumentType } from "@/types/suppliers";
import { supplierDocumentTypeLabel } from "@/utils/suppliers";

interface DocumentTypeBadgeProps {
    type: SupplierDocumentType;
}

const DocumentTypeBadge = ({ type }: DocumentTypeBadgeProps) => {
    return (
        <span className="sup-badge sup-badge--type sup-badge--doc-type">
            {supplierDocumentTypeLabel(type)}
        </span>
    );
};

export default DocumentTypeBadge;