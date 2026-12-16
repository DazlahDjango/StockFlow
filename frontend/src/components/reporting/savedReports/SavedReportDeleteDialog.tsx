// frontend/src/components/reporting/savedReports/SavedReportDeleteDialog.tsx

import ConfirmActionDialog from "../common/ConfirmActionDialog";
import type { SavedReport } from "@/types/reporting";

export interface SavedReportDeleteDialogProps {
    open: boolean;
    report: SavedReport | null;
    loading?: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    className?: string;
}

const SavedReportDeleteDialog = ({ open, report, loading = false, onConfirm, onCancel, className = "" }: SavedReportDeleteDialogProps) => (
    <ConfirmActionDialog
        open={open}
        title="Delete saved report?"
        description={report ? `\u201C${report.name}\u201D will be deleted. This cannot be undone.` : "Delete this saved report?"}
        confirmLabel="Delete"
        cancelLabel="Cancel"
        tone="danger"
        loading={loading}
        onConfirm={onConfirm}
        onCancel={onCancel}
        className={className}
    />
);

export default SavedReportDeleteDialog;