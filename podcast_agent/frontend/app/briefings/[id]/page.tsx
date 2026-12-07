"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import DeleteBriefing from "@/components/DeleteBriefing";
import EpisodeList from "@/components/EpisodeList";
import EpisodeProgress from "@/components/EpisodeProgress";
import Icon from "@/components/Icon";
import {
  ErrorText,
  IconSquare,
  Loading,
  PageTitle,
  Stat,
  cardClass,
  headingClass,
  mutedClass,
} from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import { CATEGORIES } from "@/lib/categories";
import { formatNextRun, formatTime } from "@/lib/format";
import type { Briefing, Episode, EpisodeDetail } from "@/lib/types";

const LEAD_TIME_MS = 30 * 60_000; // LEAD_TIME in podcast_agent/scheduler/jobs.py

// /briefings/7: one briefing and its episodes, newest first. Like /episodes/[id],
// the folder name [id] makes "7" available as params.id.
export default function BriefingPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [briefing, setBriefing] = useState<Briefing | null>(null);
  const [episodes, setEpisodes] = useState<Episode[]>([]);
  const [inProgress, setInProgress] = useState<EpisodeDetail | null>(null);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      const [b, e] = await Promise.all([
        api<Briefing>(`/briefings/${id}`),
        api<Episode[]>(`/briefings/${id}/episodes`),
      ]);
      const pending = e.find((episode) => episode.status === "pending");
      setInProgress(pending ? await api<EpisodeDetail>(`/episodes/${pending.id}`) : null);
      setBriefing(b);
      setEpisodes(e);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not load");
    }
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  // Due within the scheduler's lead time: it starts the episode within the next 30 s
  const startsNow =
    briefing !== null && Date.parse(briefing.next_run_at) - Date.now() < LEAD_TIME_MS;
  // While an episode is being made, check every 5 s so this page follows it.
  const generating = startsNow || inProgress !== null;
  useEffect(() => {
    if (!generating) return;
    const timer = setInterval(load, 5_000);
    return () => clearInterval(timer);
  }, [generating, load]);

  // Once the page is loaded, one failed check isn't worth replacing it with an error
  if (error && !briefing) return <ErrorText>{error}</ErrorText>;
  if (!briefing) return <Loading />;

  const { label, icon, color } = CATEGORIES[briefing.category];

  return (
    <>
      <Link href="/" className={`mb-4 inline-flex items-center gap-1 hover:underline ${mutedClass}`}>
        <Icon name="arrowLeft" className="size-4" /> All briefings
      </Link>
      <PageTitle title={briefing.topic}>
        {label} · {briefing.timezone}
      </PageTitle>

      <div className={`flex items-center gap-6 ${cardClass}`}>
        <div className="hidden sm:block">
          <IconSquare icon={icon} color={color} />
        </div>
        <Stat label="Daily at">{formatTime(briefing.daily_time)}</Stat>
        <Stat label="Next episode">{formatNextRun(briefing.next_run_at)}</Stat>
        <div className="ml-auto">
          <DeleteBriefing briefing={briefing} onDeleted={() => router.push("/")} />
        </div>
      </div>

      {generating && (
        <div className="mt-3">
          <EpisodeProgress episode={inProgress} />
        </div>
      )}

      <h2 className={headingClass}>Episodes</h2>
      <EpisodeList episodes={episodes} />
    </>
  );
}
