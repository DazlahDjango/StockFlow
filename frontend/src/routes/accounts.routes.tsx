import { lazy } from "react";
import { Navigate, type RouteObject } from "react-router-dom";
import { ACCOUNTS_ROUTES } from "@/constants/routes/accounts";

// Public Auth Pages
const LoginPage = lazy(() => import("@/pages/accounts/LoginPage"));
const RegisterPage = lazy(() => import("@/pages/accounts/RegisterPage"));
const ForgotPasswordPage = lazy(() => import("@/pages/accounts/ForgotPasswordPage"));
const ResetPasswordPage = lazy(() => import("@/pages/accounts/ResetPasswordPage"));
const VerifyEmailPage = lazy(() => import("@/pages/accounts/VerifyEmailPage"));
const AcceptInvitationPage = lazy(() => import("@/pages/accounts/AcceptInvitationPage"));

// Private Pages (Require Auth)
const MfaChallengePage = lazy(() => import("@/pages/accounts/MfaChallengePage"));
const UsersPage = lazy(() => import("@/pages/accounts/UsersPage"));
const UserDetailPage = lazy(() => import("@/pages/accounts/UserDetailPage"));
const ProfilePage = lazy(() => import("@/pages/accounts/ProfilePage"));
const PreferencesPage = lazy(() => import("@/pages/accounts/PreferencesPage"));
const SecurityPage = lazy(() => import("@/pages/accounts/SecurityPage"));
const RolesPage = lazy(() => import("@/pages/accounts/RolesPage"));
const PermissionsPage = lazy(() => import("@/pages/accounts/PermissionsPage"));

export const accountsPublicRoutes: RouteObject[] = [
    { index: true, element: <Navigate to={ACCOUNTS_ROUTES.login} replace /> },
    { path: ACCOUNTS_ROUTES.login, element: <LoginPage /> },
    { path: ACCOUNTS_ROUTES.register, element: <RegisterPage /> },
    { path: ACCOUNTS_ROUTES.forgotPassword, element: <ForgotPasswordPage /> },
    { path: ACCOUNTS_ROUTES.resetPassword, element: <ResetPasswordPage /> },
    { path: ACCOUNTS_ROUTES.verifyEmail, element: <VerifyEmailPage /> },
    { path: ACCOUNTS_ROUTES.acceptInvitation, element: <AcceptInvitationPage /> },
];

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