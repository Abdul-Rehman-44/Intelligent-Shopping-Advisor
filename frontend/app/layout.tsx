import "./globals.css";
import { ReactNode } from "react";

export const metadata = {
  title: "ShopIQ — Intelligent Shopping Advisor",
  description:
    "AI-powered product recommendations with 100% live Daraz scraping for every query.",
  keywords: "shopping, AI, advisor, price comparison, live scraping",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@500&display=swap"
          rel="stylesheet"
        />
      </head>
      <body>{children}</body>
    </html>
  );
}
