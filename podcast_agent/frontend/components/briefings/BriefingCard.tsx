import Link from "next/link";
import type { CSSProperties } from "react";

import DeleteBriefing from "@/components/briefings/DeleteBriefing";
import IconSquare from "@/components/ui/IconSquare";
import Stat from "@/components/ui/Stat";
import { linkCardClass, mutedClass } from "@/components/ui/styles";
import { CATEGORIES } from "@/lib/categories";
import { formatNextRun, formatTime } from "@/lib/format";
import type { Briefing } from "@/lib/types";

// Opens the briefing's page with its episodes.
export default function BriefingCard({
  briefing,
  onDeleted,
  style,
}: {
  briefing: Briefing;
  onDeleted: () => void;
  style: CSSProperties;
}) {
  const { label, icon, color } = CATEGORIES[briefing.category];

  return (
    <div className={`relative ${linkCardClass}`} style={style}>
      <IconSquare icon={icon} color={color} />
      <div className="min-w-0 flex-1">
        {/* after:inset-0 stretches the link over the card. The delete button can't be
            inside the link, so it sits on top of it. */}
        <Link
          href={`/briefings/${briefing.id}`}
          className="font-semibold wrap-break-word after:absolute after:inset-0"
        >
          {briefing.topic}
        </Link>
        <div className={mutedClass}>
          {label} · daily at {formatTime(briefing.daily_time)}
        </div>
      </div>
      <div className="hidden shrink-0 text-right sm:block">
        <Stat label="Next">{formatNextRun(briefing.next_run_at)}</Stat>
      </div>
      <DeleteBriefing briefing={briefing} onDeleted={onDeleted} />
    </div>
  );
}
