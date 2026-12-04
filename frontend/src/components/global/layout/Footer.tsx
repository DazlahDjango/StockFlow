import React from "react";
import { LuGithub, LuTwitter, LuLinkedin } from "react-icons/lu";

interface FooterProps {
    tenantName?: string;
}

export const Footer: React.FC<FooterProps> = ({ tenantName }) => {
    const currentYear = new Date().getFullYear();

    return (
        <footer className="sf-footer">
            <div className="sf-footer-content">
                <div className="sf-footer-brand">
                    <span className="sf-footer-copyright">
                        © {currentYear} StockFlow {tenantName && `| ${tenantName}`}
                    </span>
                    <span className="sf-footer-version">v2.0.0</span>
                </div>

                <div className="sf-footer-links">
                    <a href="/privacy" className="sf-footer-link">Privacy Policy</a>
                    <a href="/terms" className="sf-footer-link">Terms of Service</a>
                    <a href="/help" className="sf-footer-link">Help Center</a>
                </div>

                <div className="sf-footer-socials">
                    <a href="https://github.com" target="_blank" rel="noreferrer" className="sf-footer-social" aria-label="GitHub">
                        <LuGithub size={18} />
                    </a>
                    <a href="https://twitter.com" target="_blank" rel="noreferrer" className="sf-footer-social" aria-label="Twitter">
                        <LuTwitter size={18} />
                    </a>
                    <a href="https://linkedin.com" target="_blank" rel="noreferrer" className="sf-footer-social" aria-label="LinkedIn">
                        <LuLinkedin size={18} />
                    </a>
                </div>
            </div>
        </footer>
    );
};

export default Footer;