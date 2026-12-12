import { ChevronRight } from "lucide-react";
import type { Sequence } from "@/types/procurement";
import { sequenceResetPolicyLabel, sequenceScopeLabel } from "@/utils/procurement";

interface SequenceTableProps {
    items: Sequence[];
    onSelect?: (id: string) => void;
    className?: string;
}

export const SequenceTable = ({ items, onSelect, className }: SequenceTableProps) => {
    return (
        <div className={`proc-table-wrap ${className ?? ""}`.trim()}>
            <table className="proc-table">
                <thead>
                    <tr>
                        <th className="proc-table__th">Scope</th>
                        <th className="proc-table__th">Name</th>
                        <th className="proc-table__th">Prefix</th>
                        <th className="proc-table__th proc-table__th--right">Next</th>
                        <th className="proc-table__th">Reset policy</th>
                        <th className="proc-table__th">Active</th>
                        <th className="proc-table__th" />
                    </tr>
                </thead>
                <tbody>
                    {items.map((item) => (
                        <tr key={item.id} className="proc-table__row" onClick={() => onSelect?.(item.id)}>
                            <td className="proc-table__td">{sequenceScopeLabel(item.scope)}</td>
                            <td className="proc-table__td">{item.name}</td>
                            <td className="proc-table__td"><code className="proc-reference-cell__code">{item.prefix}</code></td>
                            <td className="proc-table__td proc-table__td--right">{String(item.next_value).padStart(item.padding, "0")}</td>
                            <td className="proc-table__td">{sequenceResetPolicyLabel(item.reset_policy)}</td>
                            <td className="proc-table__td">{item.is_active ? "Yes" : "No"}</td>
                            <td className="proc-table__td proc-table__td--right"><ChevronRight size={16} /></td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default SequenceTable;