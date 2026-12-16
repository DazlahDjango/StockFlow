// frontend/src/components/reporting/reports/ReportKeyBadge.tsx

import { FileText } from "lucide-react";

export interface ReportKeyBadgeProps {
    reportKey: string;
    label?: string;
    className?: string;
}

const ReportKeyBadge = ({ reportKey, label, className = "" }: ReportKeyBadgeProps) => (
    <span className={`rpt-report-key-badge ${className}`.trim()}>
        <FileText size={12} />
        <span className="rpt-report-key-badge__label">{label ?? reportKey}</span>
    </span>
);

export default ReportKeyBadge;