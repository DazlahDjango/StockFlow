import { useParams } from "react-router-dom";
import { ApprovalDetail } from "@/components/procurement/approvals";

export const ApprovalDetailPage = () => {
    const { approvalId = "" } = useParams();
    return <ApprovalDetail approvalId={approvalId} />;
};

export default ApprovalDetailPage;