import type { ReactNode } from "react";

export interface LineItemsColumn<T> {
    key: string;
    header: string;
    align?: "left" | "right" | "center";
    width?: string;
    render: (line: T, index: number) => ReactNode;
}

interface LineItemsTableProps<T> {
    lines: T[];
    columns: LineItemsColumn<T>[];
    getRowKey?: (line: T, index: number) => string;
    emptyMessage?: string;
    className?: string;
    totalLabel?: string;
    totalValue?: ReactNode;
}

const defaultRowKey = <T,>(line: T, index: number): string => {
    if (line && typeof line === "object" && "id" in line) {
        const candidate = line as { id?: string };
        if (candidate.id) {
            return candidate.id;
        }
    }
    return `line-${index}`;
};

export const LineItemsTable = <T,>({ lines, columns, getRowKey, emptyMessage = "No line items.", className, totalLabel, totalValue }: LineItemsTableProps<T>) => {
    const rowKey = getRowKey ?? defaultRowKey;
    return (
        <div className={`proc-line-items ${className ?? ""}`.trim()}>
            <table className="proc-line-items__table">
                <thead>
                    <tr>
                        {columns.map((column) => (
                            <th key={column.key} style={column.width ? { width: column.width } : undefined} className={`proc-line-items__th proc-line-items__th--${column.align ?? "left"}`}>
                                {column.header}
                            </th>
                        ))}
                    </tr>
                </thead>
                <tbody>
                    {lines.length === 0 ? (
                        <tr>
                            <td className="proc-line-items__empty" colSpan={columns.length}>
                                {emptyMessage}
                            </td>
                        </tr>
                    ) : (
                        lines.map((line, index) => (
                            <tr key={rowKey(line, index)} className="proc-line-items__row">
                                {columns.map((column) => (
                                    <td key={column.key} className={`proc-line-items__td proc-line-items__td--${column.align ?? "left"}`}>
                                        {column.render(line, index)}
                                    </td>
                                ))}
                            </tr>
                        ))
                    )}
                </tbody>
                {totalLabel ? (
                    <tfoot>
                        <tr>
                            <td className="proc-line-items__total-label" colSpan={Math.max(columns.length - 1, 1)}>
                                {totalLabel}
                            </td>
                            <td className="proc-line-items__total-value proc-line-items__td--right">{totalValue}</td>
                        </tr>
                    </tfoot>
                ) : null}
            </table>
        </div>
    );
};

export default LineItemsTable;