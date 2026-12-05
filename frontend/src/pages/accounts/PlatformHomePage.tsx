import React from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { useAuth } from "@/hooks/accounts";

const PlatformHomePage: React.FC = () => {
    const navigate = useNavigate();
    const { user, logout } = useAuth();

    const handleLogout = async (): Promise<void> => {
        try {
            await logout();
        } catch {
            toast.error("Could not notify the server that you signed out.");
        } finally {
            navigate("/platform/login", { replace: true });
        }
    };

    return (
        <main className="sf-p-8">
            <h1>Platform administration</h1>
            <p>Signed in as {user?.email}</p>
            <button type="button" onClick={handleLogout}>Sign out</button>
        </main>
    );
};

export default PlatformHomePage;
