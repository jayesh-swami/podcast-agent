import Link from "next/link";

import ThemeToggle from "@/components/layout/ThemeToggle";
import UserMenu from "@/components/layout/UserMenu";

export default function Header() {
  return (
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
  );
}
