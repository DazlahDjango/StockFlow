// frontend/src/components/sales/common/TimelineList.tsx

import { Circle } from "lucide-react";
import type { TimelineEntry } from "@/utils/sales";

interface TimelineListProps {
    entries: TimelineEntry[];
    emptyMessage?: string;
}

export const TimelineList = ({ entries, emptyMessage = "No timeline events yet." }: TimelineListProps) => {
    if (entries.length === 0) {
        return <div className="sls-timeline-empty">{emptyMessage}</div>;
    }

    return (
        <div className="sls-timeline">
            {entries.map((entry) => (
                <div key={entry.id} className="sls-timeline-item">
                    <div className={`sls-timeline-marker sls-tone-${entry.tone}`}>
                        <Circle size={10} fill="currentColor" />
                    </div>
                    <div className="sls-timeline-content">
                        <div className="sls-timeline-header">
                            <span className="sls-timeline-label">{entry.label}</span>
                            <time className="sls-timeline-time" dateTime={entry.timestamp}>
                                {new Date(entry.timestamp).toLocaleString()}
                            </time>
                        </div>
                        <div className="sls-timeline-desc">{entry.description}</div>
                    </div>
                </div>
            ))}
        </div>
    );
};

export default TimelineList;