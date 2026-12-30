import type { Metadata } from "next";
import "./globals.css";
import { APP_META, DEVELOPER_INFO } from "@/lib/config";

export const metadata: Metadata = {
  title: `${APP_META.name} v${APP_META.version} | AI Retail & E-Commerce Intelligence Platform`,
  description:
    "Artificial Intelligence in Retail and E-commerce: Transforming Customer Experience — Personalized Recommendations, Conversational Support, Ethical Dynamic Pricing, Purchase Intent ML, and Retail Analytics.",
  authors: [{ name: DEVELOPER_INFO.name, url: DEVELOPER_INFO.githubRepo }],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 text-slate-900 antialiased">{children}</body>
    </html>
  );
}
