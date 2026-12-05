// frontend/src/components/catalog/unitsOfMeasure/UnitOfMeasureList.tsx

import type { UnitOfMeasure } from "@/types/catalog";
import { UnitOfMeasureCard } from "./UnitOfMeasureCard";

export interface UnitOfMeasureListProps {
    units: UnitOfMeasure[];
    onEdit: (uom: UnitOfMeasure) => void;
    onDelete: (uom: UnitOfMeasure) => void;
}

export const UnitOfMeasureList = ({ units, onEdit, onDelete }: UnitOfMeasureListProps) => {
    return (
        <div className="cat-grid-layout">
            {units.map((uom) => (
                <UnitOfMeasureCard
                    key={uom.id}
                    uom={uom}
                    onEdit={onEdit}
                    onDelete={onDelete}
                />
            ))}
        </div>
    );
};

export default UnitOfMeasureList;