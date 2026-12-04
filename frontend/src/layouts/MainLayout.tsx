import React, { useState } from "react";
import { Outlet } from "react-router-dom";
import { Sidebar, Topbar, Footer } from "@/components/global";
import { useActiveTenant } from "@/providers/tenant/TenantProvider";

export const MainLayout: React.FC = () => {
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const { tenant } = useActiveTenant();

  return (
    <div className="sf-dashboard-layout">
      {/* Sidebar (Fixed on desktop, off-canvas on mobile) */}
      <Sidebar
        isOpen={isSidebarOpen}
        onClose={() => setIsSidebarOpen(false)}
      />

      {/* Main Content Area */}
      <div className="sf-main-wrapper">
        {/* Topbar (Sticky at top) */}
        <Topbar
          onToggleSidebar={() => setIsSidebarOpen(!isSidebarOpen)}
        />

        {/* Dynamic Page Content */}
        <main className="sf-dashboard-content">
          <Outlet />
        </main>

        {/* Footer */}
        <Footer tenantName={tenant?.name} />
      </div>
    </div>
  );
};

export default MainLayout;