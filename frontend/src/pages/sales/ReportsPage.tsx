// frontend/src/pages/sales/ReportsPage.tsx

import { useState } from "react";
import { SalesPageHeader } from "@/components/sales/common";
import { SalesSummaryCard, SalesByDayChart, SalesByMonthChart, SalesByCustomerTable, SalesByProductTable, DispatchSummaryCard, ReturnSummaryCard, CustomerValueTable, AgingReportTable, TopCustomersTable, ReportFilterBar } from "@/components/sales/reports";

export const ReportsPage = () => {
    const [startDate, setStartDate] = useState("");
    const [endDate, setEndDate] = useState("");

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title="Sales Reports" description="Revenue, dispatch, returns, and aging analysis" />

            <ReportFilterBar
                startDate={startDate}
                endDate={endDate}
                onStartDateChange={setStartDate}
                onEndDateChange={setEndDate}
                rightActions={<button className="sls-btn sls-btn-secondary">Export</button>}
            />

            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <SalesSummaryCard data={null} isLoading />
                <DispatchSummaryCard data={null} isLoading />
                <ReturnSummaryCard data={null} isLoading />
                <AgingReportTable data={null} isLoading />
            </div>

            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <SalesByDayChart data={null} isLoading />
                <SalesByMonthChart data={null} isLoading />
            </div>

            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <SalesByCustomerTable data={null} isLoading />
                <SalesByProductTable data={null} isLoading />
            </div>

            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <CustomerValueTable data={null} isLoading />
                <TopCustomersTable data={null} isLoading />
            </div>
        </div>
    );
};

export default ReportsPage;