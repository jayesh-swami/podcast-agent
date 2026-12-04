import type { Metadata } from "next";
import Link from "next/link";

import UserMenu from "@/components/UserMenu";

import "./globals.css";

export const metadata: Metadata = {
  title: "Daily Briefings",
  description: "A topic and a time in, a five-minute podcast every day.",
};

// Wraps every page. This file is a server component (no "use client"), so the
// signed-in account and sign-out link live in a client component.
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="border-b border-zinc-200 dark:border-zinc-800">
          <div className="mx-auto flex max-w-2xl items-center justify-between px-4 py-5">
            <Link href="/" className="flex items-center gap-2 font-semibold">
              {/* app/icon.svg: the favicon, which Next.js serves at /icon.svg */}
              <img src="/icon.svg" alt="" width={24} height={24} />
              Daily Briefings
            </Link>
            <UserMenu />
          </div>
        </header>
        <main className="mx-auto max-w-2xl px-4 pt-6 pb-12">{children}</main>
      </body>
    </html>
  );
}
