"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import EpisodeList from "@/components/EpisodeList";
import Icon from "@/components/Icon";
import {
  ErrorText,
  IconSquare,
  LinkButton,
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
  if (!briefing) return <Loading />;

  const { label, icon, color } = CATEGORIES[briefing.category];

  return (
    <>
      <Link href="/" className={`mb-4 inline-flex items-center gap-1 hover:underline ${mutedClass}`}>
        <Icon name="arrowLeft" className="size-4" /> All briefings
      </Link>
      <PageTitle title={briefing.topic}>
        {label} · {briefing.timezone} · <LinkButton onClick={remove}>Delete</LinkButton>
      </PageTitle>

      <div className={`flex items-center gap-6 ${cardClass}`}>
        <IconSquare icon={icon} color={color} />
        <Stat label="Daily at">{formatTime(briefing.daily_time)}</Stat>
        <Stat label="Next episode">{formatNextRun(briefing.next_run_at)}</Stat>
      </div>

      <h2 className={headingClass}>Episodes</h2>
      <EpisodeList episodes={episodes} />
    </>
  );
}
