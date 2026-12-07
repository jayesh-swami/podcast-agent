import Link from "next/link";

import Button from "@/components/ui/Button";
import IconSquare from "@/components/ui/IconSquare";
import { mutedClass } from "@/components/ui/styles";

// Instead of a page that can't be shown: what happened, and what to do now.
export default function ErrorPage({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="mt-12 flex flex-col items-center text-center motion-safe:animate-rise" role="alert">
      <IconSquare icon="alert" />
      <h1 className="mt-4 text-2xl font-bold tracking-tight">We couldn&apos;t show this page</h1>
      <p className={`mt-1 ${mutedClass}`}>{message}</p>
      <div className="mt-6 flex items-center gap-6">
        {onRetry && <Button onClick={onRetry}>Try again</Button>}
        <Link href="/" className="font-medium underline transition hover:text-orange-600 dark:hover:text-orange-400">
          Back to home
        </Link>
      </div>
    </div>
  );
}
