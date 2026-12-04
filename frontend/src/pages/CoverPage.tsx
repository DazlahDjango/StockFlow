import React from "react";
import { Link } from "react-router-dom";
import { LuBoxes, LuArrowRight, LuShieldCheck, LuChartBar, LuZap } from "react-icons/lu";

const CoverPage: React.FC = () => {
    return (
        <div className="cover-page">
            {/* Navbar */}
            <nav className="cover-nav">
                <div className="cover-brand">
                    <LuBoxes size={28} className="sf-text-primary" />
                    <span>StockFlow</span>
                </div>
                <div className="cover-nav-actions">
                    {/* Using root paths since no tenant is selected yet */}
                    <Link to="/accounts/login" className="sf-btn sf-btn-ghost">
                        Sign In
                    </Link>
                    <Link to="/accounts/register" className="sf-btn sf-btn-primary">
                        Get Started
                    </Link>
                </div>
            </nav>

            {/* Hero Section */}
            <main className="cover-hero">
                <div className="cover-badge">
                    <span className="cover-badge-dot" />
                    Version 2.0 Now Available
                </div>
                <h1 className="cover-title">
                    The most powerful <br />
                    <span className="sf-text-primary">Inventory Management</span> platform.
                </h1>
                <p className="cover-subtitle">
                    Manage products, warehouses, suppliers, and stock levels with a unified, multi-tenant platform designed for scale.
                </p>
                <div className="cover-cta">
                    <Link to="/accounts/register" className="sf-btn sf-btn-primary sf-btn-lg">
                        Start for free <LuArrowRight size={18} />
                    </Link>
                </div>

                {/* Feature Grid */}
                <div className="cover-features">
                    <div className="cover-feature-card">
                        <div className="cover-feature-icon"><LuShieldCheck size={24} /></div>
                        <h3>Bank-grade Security</h3>
                        <p>Role-based access control, MFA, and full audit trails for every action.</p>
                    </div>
                    <div className="cover-feature-card">
                        <div className="cover-feature-icon"><LuChartBar size={24} /></div>
                        <h3>Real-time Analytics</h3>
                        <p>Live dashboards to track stock levels, purchasing, and sales performance.</p>
                    </div>
                    <div className="cover-feature-card">
                        <div className="cover-feature-icon"><LuZap size={24} /></div>
                        <h3>Automated Workflows</h3>
                        <p>Set up reorder points, stock alerts, and automated replenishment.</p>
                    </div>
                </div>
            </main>
        </div>
    );
};

export default CoverPage;