import Link from "next/link";

import Icon from "@/components/ui/Icon";
import { formatDate } from "@/lib/format";
import type { Episode } from "@/lib/types";

// The big card on the home page: the newest episode, one click away.
export default function LatestEpisode({ episode, topic }: { episode: Episode; topic: string }) {
  return (
    <Link
      href={`/episodes/${episode.id}`}
      className="group mb-3 flex items-center gap-4 rounded-2xl border border-zinc-900 bg-zinc-900 text-white dark:border-zinc-800 p-5 shadow-lg transition hover:shadow-xl dark:hover:border-zinc-600 motion-safe:animate-rise motion-safe:hover:-translate-y-0.5"
    >
      <span className="grid size-14 shrink-0 place-items-center rounded-full bg-orange-600 transition motion-safe:group-hover:scale-105">
        <Icon name="play" className="size-7 fill-current" />
      </span>
      <span className="min-w-0">
        <span className="block text-xs font-semibold tracking-wider text-orange-400 uppercase">Latest episode</span>
        <span className="line-clamp-2 text-lg font-semibold">{topic}</span>
        <span className="block text-sm text-zinc-400">{formatDate(episode.episode_date)}</span>
      </span>
    </Link>
  );
}
