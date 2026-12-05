import type {
    User, Session, MFADevice, APIKey, Role, Permission,
    UserProfile, UserPreferences, Invitation, AuthScope, AuthTokens
} from "@/types/accounts";
import type { PaginatedState, EntityState } from "./selectors/base.selectors";

export interface AuthState {
    user: User | null;
    tokens: AuthTokens | null;
    authScope: AuthScope | null;
    tenantSlug: string | null;
    initialized: boolean;
    loading: boolean;
    submitting: boolean;
    error: unknown | null;
    mfaRequired: boolean;
    mfaToken: string | null;
}

export interface AccountsState {
    auth: AuthState;
    users: PaginatedState<User> & { entity: User | null };
    profile: EntityState<UserProfile>;
    preferences: EntityState<UserPreferences>;
    sessions: PaginatedState<Session> & { entity: Session | null };
    mfa: PaginatedState<MFADevice> & { entity: MFADevice | null };
    apiKeys: PaginatedState<APIKey> & { entity: APIKey | null };
    roles: PaginatedState<Role> & { entity: Role | null };
    permissions: PaginatedState<Permission> & { entity: Permission | null };
    invitations: PaginatedState<Invitation>;
}