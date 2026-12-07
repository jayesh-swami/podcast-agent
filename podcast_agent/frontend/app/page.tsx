"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import BriefingForm from "@/components/BriefingForm";
import BriefingTiles from "@/components/BriefingTiles";
import LatestEpisode from "@/components/LatestEpisode";
import { IconSquare, Loading, PageTitle, Stat, cardClass, headingClass } from "@/components/ui";
import { api } from "@/lib/api";
import { formatNextRun } from "@/lib/format";
import type { Briefing, Episode } from "@/lib/types";

const MAX_BRIEFINGS = 3; // MAX_BRIEFINGS_PER_USER in podcast_agent/api/constants.py

// Home: the latest episode, a form for a new briefing, then a card per briefing. api() sends signed-out
// users to /login.
export default function HomePage() {
  const router = useRouter();
  const [briefings, setBriefings] = useState<Briefing[] | null>(null);
  const [episodes, setEpisodes] = useState<Episode[]>([]);

  const load = useCallback(async () => {
    const [b, e] = await Promise.all([
      api<Briefing[]>("/briefings"),
      api<Episode[]>("/episodes"), // newest first
    ]);
    setBriefings(b);
    setEpisodes(e);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  if (briefings === null) return <Loading />;

  const latest = episodes.find((e) => e.status === "ready");
  const latestTopic = briefings.find((b) => b.id === latest?.briefing_id)?.topic;
  const nextRun = briefings.map((b) => b.next_run_at).sort()[0];

  return (
    <>
      <PageTitle title="Your briefings">A five-minute podcast on each topic, every day</PageTitle>

      {latest && latestTopic && <LatestEpisode episode={latest} topic={latestTopic} />}

      <div className="mb-3 grid grid-cols-2 gap-3">
        <div className={`flex flex-col gap-3 sm:flex-row sm:items-center ${cardClass}`}>
          <IconSquare icon="headphones" />
          <Stat label="Briefings">
            {briefings.length} of {MAX_BRIEFINGS}
          </Stat>
        </div>
        <div className={`flex flex-col gap-3 sm:flex-row sm:items-center ${cardClass}`}>
          <IconSquare icon="clock" />
          <Stat label="Next episode">{nextRun ? formatNextRun(nextRun) : "None yet"}</Stat>
        </div>
      </div>

      <div className={cardClass}>
        <h2 className="mb-3 text-lg font-semibold">New briefing</h2>
        <BriefingForm briefingCount={briefings.length} onCreated={(b) => router.push(`/briefings/${b.id}`)} />
      </div>

      <h2 className={headingClass}>Topics</h2>
      <BriefingTiles briefings={briefings} onDeleted={load} />
    </>
  );
}
