import { calculateUtilization, getCapacityStatusColor } from "@/utils/warehouse/capacity.util";

interface CapacityUtilizationBarProps {
    used: string | number;
    capacity: string | number;
}

export const CapacityUtilizationBar = ({ used, capacity }: CapacityUtilizationBarProps) => {
    const ratio = calculateUtilization(used, capacity);
    const color = getCapacityStatusColor(ratio / 100);

    return (
        <div className="war-progress-container">
            <div className="war-progress-bar" style={{ width: `${Math.min(ratio, 100)}%`, backgroundColor: color }} />
            <span className="war-progress-text">{ratio.toFixed(1)}%</span>
        </div>
    );
};

export default CapacityUtilizationBar;