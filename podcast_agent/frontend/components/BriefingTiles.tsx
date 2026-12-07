import Link from "next/link";

import DeleteBriefing from "@/components/DeleteBriefing";
import { IconSquare, Stat, linkCardClass, mutedClass, staggered } from "@/components/ui";
import { CATEGORIES } from "@/lib/categories";
import { formatNextRun, formatTime } from "@/lib/format";
import type { Briefing } from "@/lib/types";

// One card per briefing; a card opens the briefing's page with its episodes.
export default function BriefingTiles({
  briefings,
  onDeleted,
}: {
  briefings: Briefing[];
  onDeleted: () => void;
}) {
  if (briefings.length === 0) {
    return <p className={mutedClass}>No briefings yet. Add a topic above.</p>;
  }

  return (
    <div className="space-y-3">
      {briefings.map((b, i) => {
        const { label, icon, color } = CATEGORIES[b.category];
        return (
          <div key={b.id} className={`relative ${linkCardClass}`} style={staggered(i)}>
            <IconSquare icon={icon} color={color} />
            <div className="min-w-0 flex-1">
              {/* after:inset-0 stretches the link over the card. The delete button can't be
                  inside the link, so it sits on top of it. */}
              <Link
                href={`/briefings/${b.id}`}
                className="font-semibold wrap-break-word after:absolute after:inset-0"
              >
                {b.topic}
              </Link>
              <div className={mutedClass}>
                {label} · daily at {formatTime(b.daily_time)}
              </div>
            </div>
            <div className="hidden shrink-0 text-right sm:block">
              <Stat label="Next">{formatNextRun(b.next_run_at)}</Stat>
            </div>
            <DeleteBriefing briefing={b} onDeleted={onDeleted} />
          </div>
        );
      })}
    </div>
  );
}
