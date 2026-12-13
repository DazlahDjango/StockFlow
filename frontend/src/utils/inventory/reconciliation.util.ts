import type { ReconciliationReport } from "../../types/inventory";

export const hasViolations = (report: ReconciliationReport): boolean => report.violations.length > 0;

export const getViolationSummary = (report: ReconciliationReport): string => {
    if (!hasViolations(report)) return "All balances are healthy.";
    const codes = Array.from(new Set(report.violations.map(v => v.code)));
    return `${report.violations.length} violations detected: ${codes.join(", ")}`;
};