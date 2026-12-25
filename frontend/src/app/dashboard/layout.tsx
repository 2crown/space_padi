import DashboardHeader from "@/components/partial/DashboardHeader";
import React from "react";

const DashboardLayout = ({ children }: { children: React.ReactNode }) => {
  return (
    <div className="landing-page grid grid-rows-[auto-1fr]">
      <DashboardHeader />
      {children}
    </div>
  );
};

export default DashboardLayout;
