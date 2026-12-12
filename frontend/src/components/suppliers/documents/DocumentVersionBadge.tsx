// frontend/src/components/suppliers/documents/DocumentVersionBadge.tsx

interface DocumentVersionBadgeProps {
    version: number;
    replacesId?: number | null;
}

const DocumentVersionBadge = ({ version, replacesId }: DocumentVersionBadgeProps) => {
    if (!version || version <= 1) return null;

    return (
        <span className="sup-badge sup-badge--type" title={replacesId ? `Replaces document #${replacesId}` : undefined}>
            v{version}
        </span>
    );
};

export default DocumentVersionBadge;