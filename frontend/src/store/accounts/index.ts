import { combineReducers } from "@reduxjs/toolkit";

// Import all individual reducers
import { authReducer } from "./slices/auth.slice";
import { userReducer } from "./slices/user.slice";
import { profileReducer } from "./slices/profile.slice";
import { preferencesReducer } from "./slices/preferences.slice";
import { sessionReducer } from "./slices/session.slice";
import { mfaReducer } from "./slices/mfa.slice";
import { apiKeyReducer } from "./slices/apiKey.slice";
import { roleReducer } from "./slices/role.slice";
import { permissionReducer } from "./slices/permission.slice";
import { invitationReducer } from "./slices/invitation.slice";

// 1. Combine all accounts slices into one cohesive reducer
export const accountsReducer = combineReducers({
    auth: authReducer,
    users: userReducer,
    profile: profileReducer,
    preferences: preferencesReducer,
    sessions: sessionReducer,
    mfa: mfaReducer,
    apiKeys: apiKeyReducer,
    roles: roleReducer,
    permissions: permissionReducer,
    invitations: invitationReducer,
});

// 2. Export the combined state type for use in RootState
export type { AccountsState } from "./types";

// 3. Export Base Selectors & Types
export * from "./selectors/base.selectors";
export type { RequestState, PaginatedState, EntityState } from "./selectors/base.selectors";

// 4. Export Auth
export {
    loginThunk,
    logoutThunk,
    platformLoginThunk,
    platformLogoutThunk,
    restoreAuthThunk,
    verifyMfaThunk,
    verifyPlatformMfaThunk,
    setAuthData,
    clearAuthData,
    clearAuthError,
} from "./slices/auth.slice";
export * from "./selectors/auth.selectors";

// 5. Export Users
export { fetchUsersThunk, fetchUserThunk, createUserThunk, updateUserThunk, deleteUserThunk, activateUserThunk, deactivateUserThunk } from "./slices/user.slice";
export * from "./selectors/user.selectors";

// 6. Export Profile
export { fetchProfileThunk, updateProfileThunk, uploadAvatarThunk, removeAvatarThunk } from "./slices/profile.slice";
export * from "./selectors/profile.selectors";

// 7. Export Preferences
export { fetchPreferencesThunk, updatePreferencesThunk, resetPreferencesThunk } from "./slices/preferences.slice";
export * from "./selectors/preferences.selectors";

// 8. Export Sessions
export { fetchSessionsThunk, revokeSessionThunk, revokeAllSessionsThunk } from "./slices/session.slice";
export * from "./selectors/session.selectors";

// 9. Export MFA
export { fetchMfaDevicesThunk, enrollMfaThunk, confirmMfaThunk, disableMfaThunk, removeMfaDeviceThunk } from "./slices/mfa.slice";
export * from "./selectors/mfa.selectors";

// 10. Export API Keys
export { fetchApiKeysThunk, createApiKeyThunk, revokeApiKeyThunk } from "./slices/apiKey.slice";
export * from "./selectors/apiKey.selectors";

// 11. Export Roles
export { fetchRolesThunk, createRoleThunk, updateRoleThunk, deleteRoleThunk } from "./slices/role.slice";
export * from "./selectors/role.selectors";

// 12. Export Permissions
export { fetchPermissionsThunk } from "./slices/permission.slice";
export * from "./selectors/permission.selectors";

// 13. Export Invitations
export { sendInvitationThunk, acceptInvitationThunk, revokeInvitationThunk } from "./slices/invitation.slice";
export * from "./selectors/invitation.selectors";

// 14. Export Middlewares
export { authMiddleware } from "./middleware/auth.middleware";
export { errorMiddleware } from "./middleware/error.middleware";
export { syncMiddleware } from "./middleware/sync.middleware";