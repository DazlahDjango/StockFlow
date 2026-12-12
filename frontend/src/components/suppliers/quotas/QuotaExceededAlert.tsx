// frontend/src/components/suppliers/quotas/QuotaExceededAlert.tsx

import { LuTriangleAlert } from "react-icons/lu";

interface QuotaExceededAlertProps {
    resourceName: string;
    onUpgradeClick?: () => void;
}

const QuotaExceededAlert = ({ resourceName, onUpgradeClick }: QuotaExceededAlertProps) => {
    return (
        <div className="sup-alert sup-alert--danger">
            <div className="sup-alert__icon">
                <LuTriangleAlert size={20} />
            </div>
            <div className="sup-alert__content">
                <h4 className="sup-alert__title">Quota Limit Reached</h4>
                <p className="sup-alert__desc">You have reached the maximum allowed limit for {resourceName}. Please remove some items or contact support to increase your limit.</p>
                {onUpgradeClick && (
                    <button type="button" className="sup-btn sup-btn--danger sup-btn--sm sup-mt-2" onClick={onUpgradeClick}>
                        Request Limit Increase
                    </button>
                )}
            </div>
        </div>
    );
};

export default QuotaExceededAlert;