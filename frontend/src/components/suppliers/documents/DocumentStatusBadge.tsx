// frontend/src/components/suppliers/documents/DocumentStatusBadge.tsx

import type { SupplierDocumentStatus } from "@/types/suppliers";
import { supplierDocumentStatusLabel } from "@/utils/suppliers";

interface DocumentStatusBadgeProps {
    status: SupplierDocumentStatus;
}

const DocumentStatusBadge = ({ status }: DocumentStatusBadgeProps) => {
    return (
        <span className={`sup-badge sup-badge--doc-status sup-badge--${status}`}>
            {supplierDocumentStatusLabel(status)}
        </span>
    );
};

export default DocumentStatusBadge;