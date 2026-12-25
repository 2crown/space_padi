import PublicFooter from "@/components/partial/PublicFooter";
import PublicHeader from "@/components/partial/PublicHeader";
import React from "react";

const PublicLayout = ({ children }: { children: React.ReactNode }) => {
  return (
    <section className="w-full h-full min-h-screen grid grid-rows-[auto-1fr-auto] landing-page">
      <PublicHeader />
      {children}
      <PublicFooter />
    </section>
  );
};

export default PublicLayout;
