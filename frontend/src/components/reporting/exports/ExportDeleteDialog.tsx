// frontend/src/components/reporting/exports/ExportDeleteDialog.tsx

import ConfirmActionDialog from "../common/ConfirmActionDialog";
import type { ExportJob } from "@/types/reporting";

export interface ExportDeleteDialogProps {
    open: boolean;
    job: ExportJob | null;
    loading?: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    className?: string;
}

const ExportDeleteDialog = ({ open, job, loading = false, onConfirm, onCancel, className = "" }: ExportDeleteDialogProps) => (
    <ConfirmActionDialog
        open={open}
        title="Delete export job?"
        description={job ? `Delete "${job.report_key}" (${job.format.toUpperCase()}) and its file? This cannot be undone.` : "Delete this export job?"}
        confirmLabel="Delete"
        cancelLabel="Cancel"
        tone="danger"
        loading={loading}
        onConfirm={onConfirm}
        onCancel={onCancel}
        className={className}
    />
);

export default ExportDeleteDialog;