import { createBrowserRouter, Navigate } from "react-router-dom";
import CoverPage from "@/pages/CoverPage";
import { publicAppRoutes } from "./PublicRoutes";
import { privateAppRoutes } from "./PrivateRoutes";

export const router = createBrowserRouter([
    { path: "/", element: <CoverPage /> },
    ...publicAppRoutes,
    ...privateAppRoutes,
    { path: "/403", element: <div className="sf-p-8 text-center">403 Forbidden</div> },
    { path: "/404", element: <div className="sf-p-8 text-center">404 Not Found</div> },
    { path: "*", element: <Navigate to="/" replace /> },
]);