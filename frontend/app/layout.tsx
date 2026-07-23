import type { Metadata } from "next";
import "./globals.css";
import { GlobalHeader } from "@/components/global-header";
import { GlobalFooter } from "@/components/global-footer";
import { MobileActionDock } from "@/components/mobile-action-dock";

export const metadata: Metadata = {
  title: "CJP Mutual-Aid Platform",
  description: "Verified, privacy-safe mutual-aid coordination for essential needs.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>
        <GlobalHeader />
        {children}
        <GlobalFooter />
        <MobileActionDock />
      </body>
    </html>
  );
}
