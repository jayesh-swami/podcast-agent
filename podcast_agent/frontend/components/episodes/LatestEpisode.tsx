import Link from "next/link";

import MiniPlayer from "@/components/player/MiniPlayer";
import { formatDate } from "@/lib/format";
import type { Episode } from "@/lib/types";

// The big card on the home page: plays the newest episode, or opens its page.
export default function LatestEpisode({ episode, topic }: { episode: Episode; topic: string }) {
  return (
    <div className="mb-3">
      <MiniPlayer src={`/api/episodes/${episode.id}/audio`} label="Latest episode" preload="none">
        <Link
          href={`/episodes/${episode.id}`}
          className="line-clamp-2 text-lg font-semibold underline-offset-4 hover:underline"
        >
          {topic}
        </Link>
        <div className="text-sm text-zinc-400">{formatDate(episode.episode_date)}</div>
      </MiniPlayer>
    </div>
  );
}
