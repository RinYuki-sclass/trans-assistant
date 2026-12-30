import type { Metadata } from "next";
import "./globals.css";
import { SidebarNav } from "@/components/SidebarNav";

export const metadata: Metadata = {
  title: "JobRadar Local — Trợ lý săn việc IT cá nhân",
  description:
    "Công cụ nội bộ tự động thu thập & lọc JD Web/Mobile bằng Gemini AI Studio",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="vi">
      <body className="antialiased">
        <div className="flex min-h-screen">
          <SidebarNav />
          <main className="flex-1 min-w-0 p-6 max-w-7xl mx-auto">
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
