"use client";

import { useCallback, useEffect, useState } from "react";

import BriefingForm from "@/components/BriefingForm";
import BriefingList from "@/components/BriefingList";
import EpisodeList from "@/components/EpisodeList";
import { headingClass, mutedClass } from "@/components/ui";
import { api } from "@/lib/api";
import type { Briefing, Episode } from "@/lib/types";

// Home: the user's briefings and episodes. api() sends signed-out users to /login.
export default function HomePage() {
  const [briefings, setBriefings] = useState<Briefing[] | null>(null);
  const [episodes, setEpisodes] = useState<Episode[]>([]);

  const load = useCallback(async () => {
    const [b, e] = await Promise.all([api<Briefing[]>("/briefings"), api<Episode[]>("/episodes")]);
    setBriefings(b);
    setEpisodes(e);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  // While an episode is being made, check every 10 s so it turns "ready" by itself.
  const generating = episodes.some((e) => e.status === "pending");
  useEffect(() => {
    if (!generating) return;
    const timer = setInterval(load, 10_000);
    return () => clearInterval(timer);
  }, [generating, load]);

  if (briefings === null) return <p className={mutedClass}>Loading…</p>;

  const topics = new Map(briefings.map((b) => [b.id, b.topic]));
  return (
    <>
      <h2 className="mb-3 font-semibold">New briefing</h2>
      <BriefingForm onCreated={load} />

      <h2 className={headingClass}>Your briefings</h2>
      <BriefingList briefings={briefings} onDeleted={load} />

      <h2 className={headingClass}>Episodes</h2>
      <EpisodeList episodes={episodes} topics={topics} />
    </>
  );
}
