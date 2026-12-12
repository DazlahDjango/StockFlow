import { useEffect, useState } from "react";
import type { SequenceFilters as SequenceFiltersType, SequenceResetPolicy, SequenceScope } from "@/types/procurement";
import { SEQUENCE_RESET_POLICY_LABELS, SEQUENCE_SCOPE_LABELS } from "@/constants/custom/procurement";

interface SequenceFiltersProps {
    value: SequenceFiltersType;
    onChange: (next: SequenceFiltersType) => void;
    onReset?: () => void;
}

const SCOPE_OPTIONS = Object.entries(SEQUENCE_SCOPE_LABELS) as Array<[SequenceScope, string]>;
const POLICY_OPTIONS = Object.entries(SEQUENCE_RESET_POLICY_LABELS) as Array<[SequenceResetPolicy, string]>;

export const SequenceFilters = ({ value, onChange, onReset }: SequenceFiltersProps) => {
    const [search, setSearch] = useState(value.search ?? "");
    const [scopes, setScopes] = useState<SequenceScope[]>(Array.isArray(value.scope) ? value.scope : value.scope ? [value.scope] : []);
    const [policies, setPolicies] = useState<SequenceResetPolicy[]>(Array.isArray(value.reset_policy) ? value.reset_policy : value.reset_policy ? [value.reset_policy] : []);

    useEffect(() => {
        setSearch(value.search ?? "");
        setScopes(Array.isArray(value.scope) ? value.scope : value.scope ? [value.scope] : []);
        setPolicies(Array.isArray(value.reset_policy) ? value.reset_policy : value.reset_policy ? [value.reset_policy] : []);
    }, [value.search, value.scope, value.reset_policy]);

    const toggleScope = (scope: SequenceScope) => {
        const next = scopes.includes(scope) ? scopes.filter((s) => s !== scope) : [...scopes, scope];
        setScopes(next);
        onChange({ ...value, scope: next.length ? next : undefined });
    };

    const togglePolicy = (policy: SequenceResetPolicy) => {
        const next = policies.includes(policy) ? policies.filter((p) => p !== policy) : [...policies, policy];
        setPolicies(next);
        onChange({ ...value, reset_policy: next.length ? next : undefined });
    };

    return (
        <div className="proc-filters">
            <div className="proc-filters__row">
                <input type="search" className="proc-input proc-input--search" value={search} onChange={(event) => { setSearch(event.target.value); onChange({ ...value, search: event.target.value || undefined }); }} placeholder="Search by prefix or name" />
                <label className="proc-filters__checkbox">
                    <input type="checkbox" checked={value.is_active === true} onChange={(event) => onChange({ ...value, is_active: event.target.checked ? true : undefined })} />
                    Active only
                </label>
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onReset}>Reset</button>
            </div>
            <div className="proc-filters__chips">
                {SCOPE_OPTIONS.map(([scope, label]) => (
                    <button key={scope} type="button" className={`proc-chip ${scopes.includes(scope) ? "proc-chip--active" : ""}`.trim()} onClick={() => toggleScope(scope)}>{label}</button>
                ))}
            </div>
            <div className="proc-filters__chips">
                {POLICY_OPTIONS.map(([policy, label]) => (
                    <button key={policy} type="button" className={`proc-chip proc-chip--muted ${policies.includes(policy) ? "proc-chip--active" : ""}`.trim()} onClick={() => togglePolicy(policy)}>{label}</button>
                ))}
            </div>
        </div>
    );
};

export default SequenceFilters;