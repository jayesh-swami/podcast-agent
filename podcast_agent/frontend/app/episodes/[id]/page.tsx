"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import EpisodeProgress from "@/components/EpisodeProgress";
import Icon from "@/components/Icon";
import Player from "@/components/Player";
import { ErrorText, Loading, PageTitle, cardClass, headingClass, mutedClass } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import { formatDate } from "@/lib/format";
import type { Briefing, EpisodeDetail } from "@/lib/types";

// /episodes/42: the folder name [id] makes "42" available as params.id.
// The email for a new episode links here.
export default function EpisodePage() {
  const { id } = useParams<{ id: string }>();
  const [episode, setEpisode] = useState<EpisodeDetail | null>(null);
  const [briefing, setBriefing] = useState<Briefing | null>(null);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      const e = await api<EpisodeDetail>(`/episodes/${id}`);
      setBriefing(await api<Briefing>(`/briefings/${e.briefing_id}`));
      setEpisode(e);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not load");
    }
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  // While it's being made, check every 5 s so the player appears by itself.
  const pending = episode?.status === "pending";
  useEffect(() => {
    if (!pending) return;
    const timer = setInterval(load, 5_000);
    return () => clearInterval(timer);
  }, [pending, load]);

  if (error && !episode) return <ErrorText>{error}</ErrorText>;
  if (!episode || !briefing) return <Loading />;

  return (
    <>
      <Link
        href={`/briefings/${episode.briefing_id}`}
        className={`mb-4 inline-flex items-center gap-1 hover:underline ${mutedClass}`}
      >
        <Icon name="arrowLeft" className="size-4" /> All episodes
      </Link>
      <PageTitle title={briefing.topic}>{formatDate(episode.episode_date)}</PageTitle>

      {/* The API checks the session cookie before it sends the mp3 */}
      {episode.status === "ready" && <Player src={`/api/episodes/${episode.id}/audio`} />}
      {episode.status === "pending" && <EpisodeProgress episode={episode} />}
      {episode.status === "failed" && (
        <ErrorText>
          We couldn&apos;t make this episode. The next one comes at its usual time.
        </ErrorText>
      )}

      {episode.sources && episode.sources.length > 0 && (
        <>
          <h2 className={headingClass}>Sources</h2>
          <ul className={`space-y-4 ${cardClass}`}>
            {episode.sources.map((s) => (
              <li key={s.url}>
                <a
                  href={s.url}
                  target="_blank"
                  rel="noreferrer"
                  className="font-medium hover:text-orange-600 hover:underline dark:hover:text-orange-400"
                >
                  {s.title}
                </a>
                <div className={mutedClass}>{siteName(s.url)}</div>
              </li>
            ))}
          </ul>
        </>
      )}

      {episode.script && (
        <>
          <h2 className={headingClass}>Script</h2>
          <p className={`leading-relaxed whitespace-pre-wrap ${cardClass}`}>{episode.script}</p>
        </>
      )}
    </>
  );
}

// "https://www.example.com/news/1" -> "example.com"
function siteName(url: string) {
  return URL.canParse(url) ? new URL(url).hostname.replace(/^www\./, "") : url;
}
