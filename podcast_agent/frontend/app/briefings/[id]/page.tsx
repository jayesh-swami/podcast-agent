"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import { formatNextRun } from "@/components/BriefingTiles";
import EpisodeList from "@/components/EpisodeList";
import { ErrorText, LinkButton, headingClass, mutedClass } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import type { Briefing, Episode } from "@/lib/types";

// /briefings/7: one briefing and its episodes, newest first. Like /episodes/[id],
// the folder name [id] makes "7" available as params.id.
export default function BriefingPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [briefing, setBriefing] = useState<Briefing | null>(null);
  const [episodes, setEpisodes] = useState<Episode[]>([]);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      const [b, e] = await Promise.all([
        api<Briefing>(`/briefings/${id}`),
        api<Episode[]>(`/briefings/${id}/episodes`),
      ]);
      setBriefing(b);
      setEpisodes(e);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not load");
    }
  }, [id]);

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

  async function remove() {
    if (!briefing || !confirm(`Delete "${briefing.topic}" and all its episodes?`)) return;
    await api(`/briefings/${briefing.id}`, { method: "DELETE" });
    router.push("/");
  }

  if (error) return <ErrorText>{error}</ErrorText>;
  if (!briefing) return <p className={mutedClass}>Loading…</p>;

  return (
    <>
      <Link href="/" className={`${mutedClass} hover:underline`}>
        ← All briefings
      </Link>
      <h1 className="mt-4 text-2xl font-semibold">{briefing.topic}</h1>
      <p className={`mt-1 ${mutedClass}`}>
        <span className="capitalize">{briefing.category}</span> · daily at{" "}
        {briefing.daily_time.slice(0, 5)} ({briefing.timezone}) · next{" "}
        {formatNextRun(briefing.next_run_at)} · <LinkButton onClick={remove}>Delete</LinkButton>
      </p>

      <h2 className={headingClass}>Episodes</h2>
      <EpisodeList episodes={episodes} />
    </>
  );
}
