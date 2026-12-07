import type { Metadata } from "next";
import { Poppins } from "next/font/google";

import Header from "@/components/layout/Header";

import "./globals.css";

export const metadata: Metadata = {
  title: "Daily Briefings",
  description: "A topic and a time in, a five-minute podcast every day.",
};

// Downloaded when building, then served by us: the browser never calls Google.
const poppins = Poppins({ subsets: ["latin"], weight: ["400", "500", "600", "700"] });

// Runs before the page is drawn, so a dark page never flashes white: the choice saved by
// ThemeToggle, or else the system's setting.
const setTheme = `
  const saved = localStorage.getItem("theme");
  const dark = saved ? saved === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  document.documentElement.classList.toggle("dark", dark);
`;

// Wraps every page. This file is a server component (no "use client"), so the
// signed-in account and sign-out link live in a client component.
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    // suppressHydrationWarning: setTheme changes <html>'s class before React starts
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: `{${setTheme}}` }} />
      </head>
      <body className={poppins.className}>
        <Header />
        <main className="mx-auto max-w-2xl px-4 pt-8 pb-16">{children}</main>
      </body>
    </html>
  );
}
