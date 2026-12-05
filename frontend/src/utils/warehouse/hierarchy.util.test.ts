// Runtime validation coverage for: warehouse location tree utilities
import { describe, expect, it } from "vitest";
import type { Location, LocationTreeResponse } from "../../types/warehouse";
import { buildLocationTree, flattenLocationTree, getLocationBreadcrumbs } from "./hierarchy.util";

const location = (
    id: number,
    parent_id: number | null,
    code: string,
    sort_order: number,
    path: string,
): LocationTreeResponse => ({
    id,
    parent_id,
    code,
    slug: code.toLowerCase(),
    name: code,
    location_type: "zone",
    status: "active",
    path,
    depth: parent_id === null ? 0 : 1,
    sort_order,
});

const fullLocation = (data: LocationTreeResponse): Location => ({
    ...data,
    tenant_id: "tenant-1",
    warehouse_id: 1,
    description: "",
    barcode: "",
    is_pickable: false,
    is_receivable: false,
    is_default_receiving: false,
    is_default_dispatch: false,
    is_default_returns: false,
    is_default_quarantine: false,
    metadata: {},
    created_at: "",
    updated_at: "",
    created_by: null,
    updated_by: null,
});

describe("warehouse location hierarchy utilities", () => {
    it("builds a parent-child tree and sorts siblings", () => {
        const tree = buildLocationTree([
            location(3, 1, "B", 2, "A/B"),
            location(2, null, "B", 2, "B"),
            location(1, null, "A", 1, "A"),
            location(4, 1, "A", 1, "A/A"),
        ]);

        expect(tree.map(({ id }) => id)).toEqual([1, 2]);
        expect(tree[0].children.map(({ id }) => id)).toEqual([4, 3]);
        expect(flattenLocationTree(tree).map(({ id }) => id)).toEqual([1, 4, 3, 2]);
    });

    it("resolves breadcrumbs from a materialized location path", () => {
        const locations = [
            fullLocation(location(1, null, "A", 1, "A")),
            fullLocation(location(2, 1, "B", 1, "A/B")),
        ];

        expect(getLocationBreadcrumbs("A/B", locations).map(({ id }) => id)).toEqual([1, 2]);
    });
});
