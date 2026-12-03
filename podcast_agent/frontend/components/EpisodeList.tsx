import Link from "next/link";

import { StatusBadge, listClass, mutedClass, rowClass } from "@/components/ui";
import type { Episode } from "@/lib/types";

export default function EpisodeList({
  episodes,
  topics,
}: {
  episodes: Episode[];
  topics: Map<number, string>; // briefing id -> topic
}) {
  if (episodes.length === 0) {
    return <p className={mutedClass}>Episodes appear here after a briefing's daily time.</p>;
  }

  return (
    <ul className={listClass}>
      {episodes.map((e) => (
        <li key={e.id} className={rowClass}>
          <div>
            <Link href={`/episodes/${e.id}`} className="text-orange-700 hover:underline dark:text-orange-400">
              {topics.get(e.briefing_id) ?? "Episode"}
            </Link>
            <div className={mutedClass}>{e.episode_date}</div>
          </div>
          <StatusBadge status={e.status} />
        </li>
      ))}
    </ul>
  );
}
