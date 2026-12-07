import Link from "next/link";

import { IconSquare, LatestTag, StatusBadge, linkCardClass, mutedClass, staggered } from "@/components/ui";
import { formatDate } from "@/lib/format";
import type { Episode } from "@/lib/types";

// A briefing's episodes, in the order the API returns them (newest first).
export default function EpisodeList({ episodes }: { episodes: Episode[] }) {
  if (episodes.length === 0) {
    return <p className={mutedClass}>Episodes appear here after the briefing's daily time.</p>;
  }

  // The newest one you can listen to: today's may still be in the making
  const latest = episodes.find((e) => e.status === "ready");

  return (
    <div className="space-y-3">
      {episodes.map((e, i) => (
        <Link key={e.id} href={`/episodes/${e.id}`} className={linkCardClass} style={staggered(i)}>
          <IconSquare icon={e.status === "ready" ? "play" : "clock"} />
          <div className="min-w-0 flex-1 font-semibold">{formatDate(e.episode_date)}</div>
          <div className="flex flex-wrap justify-end gap-2">
            {e === latest && <LatestTag />}
            <StatusBadge status={e.status} />
          </div>
        </Link>
      ))}
    </div>
  );
}
