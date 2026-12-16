// frontend/src/components/reporting/exports/ExportCancelDialog.tsx

import ConfirmActionDialog from "../common/ConfirmActionDialog";
import type { ExportJob } from "@/types/reporting";

export interface ExportCancelDialogProps {
    open: boolean;
    job: ExportJob | null;
    loading?: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    className?: string;
}

const ExportCancelDialog = ({ open, job, loading = false, onConfirm, onCancel, className = "" }: ExportCancelDialogProps) => (
    <ConfirmActionDialog
        open={open}
        title="Cancel export?"
        description={job ? `Cancel the export for "${job.report_key}" (${job.format.toUpperCase()})? This cannot be undone.` : "Cancel this export?"}
        confirmLabel="Cancel export"
        cancelLabel="Keep export"
        tone="danger"
        loading={loading}
        onConfirm={onConfirm}
        onCancel={onCancel}
        className={className}
    />
);

export default ExportCancelDialog;