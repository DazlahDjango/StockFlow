import React from "react";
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
    // Fallback redirects for top-level /accounts routes (without tenant slug)
    { path: "/accounts/login", element: <Navigate to="/t/default/accounts/login" replace /> },
    { path: "/accounts/register", element: <Navigate to="/t/default/accounts/register" replace /> },

    // Tenant-scoped public auth routes
    { path: ACCOUNTS_ROUTES.LOGIN, element: <LoginPage /> },
    { path: ACCOUNTS_ROUTES.REGISTER, element: <RegisterPage /> },
    { path: ACCOUNTS_ROUTES.FORGOT_PASSWORD, element: <ForgotPasswordPage /> },
    { path: ACCOUNTS_ROUTES.RESET_PASSWORD, element: <ResetPasswordPage /> },
    { path: ACCOUNTS_ROUTES.VERIFY_EMAIL, element: <VerifyEmailPage /> },
    { path: ACCOUNTS_ROUTES.ACCEPT_INVITATION, element: <AcceptInvitationPage /> },
];

/**
 * Private Accounts Routes
 * Mount these inside your DashboardLayout (wrapped in a ProtectedRoute guard).
 */
export const accountsPrivateRoutes: RouteObject[] = [
    // Self-Service Routes
    { path: ACCOUNTS_ROUTES.PROFILE, element: <ProfilePage /> },
    { path: ACCOUNTS_ROUTES.PREFERENCES, element: <PreferencesPage /> },
    { path: ACCOUNTS_ROUTES.SECURITY, element: <SecurityPage /> },
    { path: ACCOUNTS_ROUTES.MFA_CHALLENGE, element: <MfaChallengePage /> },

    // Admin Routes (Users, Roles, Permissions)
    { path: ACCOUNTS_ROUTES.USERS, element: <UsersPage /> },
    { path: ACCOUNTS_ROUTES.USER_DETAIL, element: <UserDetailPage /> },
    { path: ACCOUNTS_ROUTES.ROLES, element: <RolesPage /> },
    { path: ACCOUNTS_ROUTES.PERMISSIONS, element: <PermissionsPage /> },
];