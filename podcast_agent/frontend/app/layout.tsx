import type { Metadata } from "next";
import Link from "next/link";

import SignOut from "@/components/SignOut";

import "./globals.css";

export const metadata: Metadata = {
  title: "Daily Briefings",
  description: "A topic and a time in, a five-minute podcast every day.",
};

// Wraps every page. This file is a server component (no "use client"), so the
// interactive sign-out button lives in its own client component.
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="border-b border-zinc-200 dark:border-zinc-800">
          <div className="mx-auto flex max-w-2xl items-center justify-between px-4 py-5">
            <Link href="/" className="font-semibold">
              Daily Briefings
            </Link>
            <SignOut />
          </div>
        </header>
        <main className="mx-auto max-w-2xl px-4 pt-6 pb-12">{children}</main>
      </body>
    </html>
  );
}
