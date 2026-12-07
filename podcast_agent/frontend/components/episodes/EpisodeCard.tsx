import Link from "next/link";
import type { CSSProperties } from "react";

import LatestTag from "@/components/episodes/LatestTag";
import StatusBadge from "@/components/episodes/StatusBadge";
import IconSquare from "@/components/ui/IconSquare";
import { linkCardClass } from "@/components/ui/styles";
import { formatDate } from "@/lib/format";
import type { Episode } from "@/lib/types";

export default function EpisodeCard({
  episode,
  latest,
  style,
}: {
  episode: Episode;
  latest: boolean;
  style: CSSProperties;
}) {
  const ready = episode.status === "ready";

  return (
    <Link href={`/episodes/${episode.id}`} className={linkCardClass} style={style}>
      <IconSquare icon={ready ? "play" : "clock"} />
      <div className="min-w-0 flex-1 font-semibold">{formatDate(episode.episode_date)}</div>
      <div className="flex flex-wrap justify-end gap-2">
        {latest && <LatestTag />}
        {!ready && <StatusBadge status={episode.status} />}
      </div>
    </Link>
  );
}
