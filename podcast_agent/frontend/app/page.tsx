"use client";

import { useCallback, useEffect, useState } from "react";

import BriefingForm from "@/components/BriefingForm";
import BriefingTiles from "@/components/BriefingTiles";
import { IconSquare, Loading, PageTitle, Stat, cardClass, headingClass } from "@/components/ui";
import { api } from "@/lib/api";
import { formatNextRun } from "@/lib/format";
import type { Briefing } from "@/lib/types";

const MAX_BRIEFINGS = 3; // MAX_BRIEFINGS_PER_USER in podcast_agent/api/constants.py

// Home: a form for a new briefing, then a card per briefing. api() sends signed-out
// users to /login.
export default function HomePage() {
  const [briefings, setBriefings] = useState<Briefing[] | null>(null);

  const load = useCallback(async () => {
    setBriefings(await api<Briefing[]>("/briefings"));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  if (briefings === null) return <Loading />;

  const nextRun = briefings.map((b) => b.next_run_at).sort()[0];

  return (
    <>
      <PageTitle title="Your briefings">A five-minute podcast on each topic, every day</PageTitle>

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
        <BriefingForm briefingCount={briefings.length} onCreated={load} />
      </div>

      <h2 className={headingClass}>Topics</h2>
      <BriefingTiles briefings={briefings} onDeleted={load} />
    </>
  );
}
