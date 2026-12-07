import type { Metadata } from "next";
import { Poppins } from "next/font/google";
import Link from "next/link";

import ThemeToggle from "@/components/ThemeToggle";
import UserMenu from "@/components/UserMenu";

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
        <header className="sticky top-0 z-10 border-b border-zinc-200/70 bg-zinc-50/70 backdrop-blur dark:border-zinc-800 dark:bg-zinc-950/70">
          <div className="mx-auto flex max-w-2xl items-center justify-between gap-4 px-4 py-3">
            <Link href="/" className="flex shrink-0 items-center gap-2 font-bold">
              {/* app/icon.svg: the favicon, which Next.js serves at /icon.svg */}
              <img src="/icon.svg" alt="" width={24} height={24} />
              Daily Briefings
            </Link>
            <div className="flex min-w-0 items-center gap-3">
              <UserMenu />
              <ThemeToggle />
            </div>
          </div>
        </header>
        <main className="mx-auto max-w-2xl px-4 pt-8 pb-16">{children}</main>
      </body>
    </html>
  );
}
