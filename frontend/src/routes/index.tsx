import { createBrowserRouter, Navigate } from "react-router-dom";
import CoverPage from "@/pages/CoverPage";
import { publicAppRoutes } from "./PublicRoutes";
import { privateAppRoutes } from "./PrivateRoutes";

export const router = createBrowserRouter([
    // 1. Landing Page (No Layout)
    { path: "/", element: <CoverPage /> },

    // 2. Public Routes (AuthLayout)
    ...publicAppRoutes,

    // 3. Private App Routes (MainLayout with Sidebar)
    ...privateAppRoutes,

    // 4. Error Routes
    { path: "/403", element: <div className="sf-p-8 text-center">403 Forbidden</div> },
    { path: "/404", element: <div className="sf-p-8 text-center">404 Not Found</div> },

    // 5. Catch-all
    { path: "*", element: <Navigate to="/" replace /> },
]);