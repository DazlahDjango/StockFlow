import { PageHeader } from "@/components/tenants/common/PageHeader";
import { DomainList } from "@/components/tenants/domains/DomainList";

export const TenantDomainsPage = () => {
    return (
        <>
            <PageHeader title="Domains" description="Custom domains routed to this workspace." />
            <DomainList />
        </>
    );
};