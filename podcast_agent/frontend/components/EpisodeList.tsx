import Link from "next/link";

import { StatusBadge, listClass, mutedClass, rowClass } from "@/components/ui";
import type { Episode } from "@/lib/types";

// A briefing's episodes, in the order the API returns them (newest first).
export default function EpisodeList({ episodes }: { episodes: Episode[] }) {
  if (episodes.length === 0) {
    return <p className={mutedClass}>Episodes appear here after the briefing's daily time.</p>;
  }

  return (
    <ul className={listClass}>
      {episodes.map((e) => (
        <li key={e.id} className={rowClass}>
          <Link href={`/episodes/${e.id}`} className="text-orange-700 hover:underline dark:text-orange-400">
            {new Date(`${e.episode_date}T00:00`).toLocaleDateString(undefined, {
              weekday: "long",
              day: "numeric",
              month: "long",
              year: "numeric",
            })}
          </Link>
          <StatusBadge status={e.status} />
        </li>
      ))}
    </ul>
  );
}
