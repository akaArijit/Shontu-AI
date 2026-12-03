import type { Metadata, Viewport } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MFD Portfolio Dashboard",
  description:
    "Local InvestWell upload and benchmark cluster graph. Data stays on this laptop.",
};

export const viewport: Viewport = {
  colorScheme: "light",
  themeColor: "#DDD0C8",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-beige-100">{children}</body>
    </html>
  );
}
