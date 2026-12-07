import Link from "next/link";

import { IconSquare, Stat, linkCardClass, mutedClass, staggered } from "@/components/ui";
import { CATEGORIES } from "@/lib/categories";
import { formatNextRun, formatTime } from "@/lib/format";
import type { Briefing } from "@/lib/types";

// One card per briefing; a card opens the briefing's page with its episodes.
export default function BriefingTiles({ briefings }: { briefings: Briefing[] }) {
  if (briefings.length === 0) {
    return <p className={mutedClass}>No briefings yet. Add a topic above.</p>;
  }

  return (
    <div className="space-y-3">
      {briefings.map((b, i) => {
        const { label, icon, color } = CATEGORIES[b.category];
        return (
          <Link key={b.id} href={`/briefings/${b.id}`} className={linkCardClass} style={staggered(i)}>
            <IconSquare icon={icon} color={color} />
            <div className="min-w-0 flex-1">
              <div className="font-semibold wrap-break-word">{b.topic}</div>
              <div className={mutedClass}>
                {label} · daily at {formatTime(b.daily_time)}
              </div>
            </div>
            <div className="hidden shrink-0 text-right sm:block">
              <Stat label="Next">{formatNextRun(b.next_run_at)}</Stat>
            </div>
          </Link>
        );
      })}
    </div>
  );
}
