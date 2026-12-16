// frontend/src/components/reporting/savedReports/SavedReportUnshareDialog.tsx

import ConfirmActionDialog from "../common/ConfirmActionDialog";
import type { SavedReport } from "@/types/reporting";

export interface SavedReportUnshareDialogProps {
    open: boolean;
    report: SavedReport | null;
    loading?: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    className?: string;
}

const SavedReportUnshareDialog = ({ open, report, loading = false, onConfirm, onCancel, className = "" }: SavedReportUnshareDialogProps) => (
    <ConfirmActionDialog
        open={open}
        title="Make saved report private?"
        description={report ? `\u201C${report.name}\u201D will no longer be visible to other users. Only you will be able to run it.` : "Make this saved report private?"}
        confirmLabel="Make private"
        cancelLabel="Keep shared"
        tone="danger"
        loading={loading}
        onConfirm={onConfirm}
        onCancel={onCancel}
        className={className}
    />
);

export default SavedReportUnshareDialog;