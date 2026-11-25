interface BreakerState {
    failures: number;
    openedAt: number | null;
    lastFailureAt: number | null;
}

export type BreakerStatus = "closed" | "open" | "half_open";

export interface BreakerConfig {
    failureThreshold: number;
    cooldownMs: number;
    scopeKey: string;
}

const DEFAULT_CONFIG: Omit<BreakerConfig, "scopeKey"> = {
    failureThreshold: 5,
    cooldownMs: 30000,
};

const states = new Map<string, BreakerState>();

const stateFor = (scopeKey: string): BreakerState => {
    let state = states.get(scopeKey);
    if (!state) {
        state = { failures: 0, openedAt: null, lastFailureAt: null };
        states.set(scopeKey, state);
    }
    return state;
};

export const circuitBreaker = {
    status(config: BreakerConfig): BreakerStatus {
        const state = stateFor(config.scopeKey);
        if (state.openedAt === null) {
            return "closed";
        }
        const elapsed = Date.now() - state.openedAt;
        if (elapsed < config.cooldownMs) {
            return "open";
        }
        return "half_open";
    },

    recordSuccess(config: BreakerConfig): void {
        const state = stateFor(config.scopeKey);
        state.failures = 0;
        state.openedAt = null;
        state.lastFailureAt = null;
    },

    recordFailure(config: BreakerConfig): void {
        const state = stateFor(config.scopeKey);
        state.failures += 1;
        state.lastFailureAt = Date.now();
        if (state.failures >= config.failureThreshold && state.openedAt === null) {
            state.openedAt = Date.now();
        }
    },

    shouldAttempt(config: BreakerConfig): boolean {
        const status = circuitBreaker.status(config);
        return status !== "open";
    },

    reset(scopeKey?: string): void {
        if (scopeKey) {
            states.delete(scopeKey);
        } else {
            states.clear();
        }
    },
};

export const buildBreakerConfig = (scopeKey: string, overrides: Partial<BreakerConfig> = {}): BreakerConfig => ({
    scopeKey,
    failureThreshold: overrides.failureThreshold ?? DEFAULT_CONFIG.failureThreshold,
    cooldownMs: overrides.cooldownMs ?? DEFAULT_CONFIG.cooldownMs,
});