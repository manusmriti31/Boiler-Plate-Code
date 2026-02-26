import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

/* =============================================================
   Root Layout
   =============================================================
   Applies the Inter font, dark background, and SEO metadata
   across the entire application.
   ============================================================= */

const inter = Inter({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-inter",
});

export const metadata: Metadata = {
  title: "Personal AI Assistant",
  description:
    "A voice-powered personal AI assistant that remembers your details, " +
    "tracks your tasks, and learns from every conversation.",
  keywords: ["AI", "voice assistant", "personal agent", "LangGraph"],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.variable} font-sans antialiased`}>
        {children}
      </body>
    </html>
  );
}
