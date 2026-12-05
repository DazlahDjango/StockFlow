import { Navigate, type RouteObject } from "react-router-dom";
import { ACCOUNTS_ROUTES } from "@/constants/routes/accounts";

// Public Auth Pages
import LoginPage from "@/pages/accounts/LoginPage";
import RegisterPage from "@/pages/accounts/RegisterPage";
import ForgotPasswordPage from "@/pages/accounts/ForgotPasswordPage";
import ResetPasswordPage from "@/pages/accounts/ResetPasswordPage";
import VerifyEmailPage from "@/pages/accounts/VerifyEmailPage";
import AcceptInvitationPage from "@/pages/accounts/AcceptInvitationPage";

// Private Pages (Require Auth)
import MfaChallengePage from "@/pages/accounts/MfaChallengePage";
import UsersPage from "@/pages/accounts/UsersPage";
import UserDetailPage from "@/pages/accounts/UserDetailPage";
import ProfilePage from "@/pages/accounts/ProfilePage";
import PreferencesPage from "@/pages/accounts/PreferencesPage";
import SecurityPage from "@/pages/accounts/SecurityPage";
import RolesPage from "@/pages/accounts/RolesPage";
import PermissionsPage from "@/pages/accounts/PermissionsPage";

/**
 * Public Accounts Routes
 * Mount these inside your AuthLayout.
 */
export const accountsPublicRoutes: RouteObject[] = [
    { index: true, element: <Navigate to={ACCOUNTS_ROUTES.login} replace /> },
    { path: ACCOUNTS_ROUTES.login, element: <LoginPage /> },
    { path: ACCOUNTS_ROUTES.register, element: <RegisterPage /> },
    { path: ACCOUNTS_ROUTES.forgotPassword, element: <ForgotPasswordPage /> },
    { path: ACCOUNTS_ROUTES.resetPassword, element: <ResetPasswordPage /> },
    { path: ACCOUNTS_ROUTES.verifyEmail, element: <VerifyEmailPage /> },
    { path: ACCOUNTS_ROUTES.acceptInvitation, element: <AcceptInvitationPage /> },
];

/**
 * Private Accounts Routes
 * Mount these inside your DashboardLayout (wrapped in a ProtectedRoute guard).
 */
export const accountsPrivateRoutes: RouteObject[] = [
    { path: ACCOUNTS_ROUTES.profile, element: <ProfilePage /> },
    { path: ACCOUNTS_ROUTES.preferences, element: <PreferencesPage /> },
    { path: ACCOUNTS_ROUTES.security, element: <SecurityPage /> },
    { path: ACCOUNTS_ROUTES.mfaChallenge, element: <MfaChallengePage /> },
    { path: ACCOUNTS_ROUTES.users, element: <UsersPage /> },
    { path: ACCOUNTS_ROUTES.userDetail, element: <UserDetailPage /> },
    { path: ACCOUNTS_ROUTES.roles, element: <RolesPage /> },
    { path: ACCOUNTS_ROUTES.permissions, element: <PermissionsPage /> },
];