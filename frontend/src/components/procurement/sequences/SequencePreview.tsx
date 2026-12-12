import type { Sequence } from "@/types/procurement";

interface SequencePreviewProps {
    sequence: Sequence | null;
}

export const SequencePreview = ({ sequence }: SequencePreviewProps) => {
    if (!sequence) {
        return null;
    }
    const formatted = `${sequence.prefix}-${String(sequence.next_value).padStart(sequence.padding, "0")}`;
    return (
        <div className="proc-sequence-preview">
            <span className="proc-sequence-preview__label">Next issued reference</span>
            <code className="proc-sequence-preview__value">{formatted}</code>
        </div>
    );
};

export default SequencePreview;