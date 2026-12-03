import Link from "next/link";

import { mutedClass } from "@/components/ui";
import type { Briefing } from "@/lib/types";

// One tile per briefing; a tile opens the briefing's page with its episodes.
export default function BriefingTiles({ briefings }: { briefings: Briefing[] }) {
  if (briefings.length === 0) {
    return <p className={mutedClass}>No briefings yet. Add a topic above.</p>;
  }

  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {briefings.map((b) => (
        <Link
          key={b.id}
          href={`/briefings/${b.id}`}
          className="rounded-lg border border-zinc-200 bg-white p-4 hover:border-orange-600 dark:border-zinc-800 dark:bg-zinc-900"
        >
          <div className="font-medium">{b.topic}</div>
          <div className={`mt-2 ${mutedClass}`}>
            <span className="capitalize">{b.category}</span> · daily at {b.daily_time.slice(0, 5)}
          </div>
          <div className={mutedClass}>Next: {formatNextRun(b.next_run_at)}</div>
        </Link>
      ))}
    </div>
  );
}

export function formatNextRun(iso: string) {
  return new Date(iso).toLocaleString(undefined, {
    weekday: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
}
