"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import Icon from "@/components/Icon";
import { ErrorText, Loading, PageTitle, StatusBadge, cardClass, headingClass, mutedClass } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import { formatDate } from "@/lib/format";
import type { EpisodeDetail } from "@/lib/types";

// /episodes/42: the folder name [id] makes "42" available as params.id.
// The email for a new episode links here.
export default function EpisodePage() {
  const { id } = useParams<{ id: string }>();
  const [episode, setEpisode] = useState<EpisodeDetail | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<EpisodeDetail>(`/episodes/${id}`)
      .then(setEpisode)
      .catch((err) => setError(err instanceof ApiError ? err.message : "Could not load"));
  }, [id]);

  if (error) return <ErrorText>{error}</ErrorText>;
  if (!episode) return <Loading />;

  return (
    <>
      <Link
        href={`/briefings/${episode.briefing_id}`}
        className={`mb-4 inline-flex items-center gap-1 hover:underline ${mutedClass}`}
      >
        <Icon name="arrowLeft" className="size-4" /> All episodes of this briefing
      </Link>
      <PageTitle title={formatDate(episode.episode_date)}>
        <StatusBadge status={episode.status} />
      </PageTitle>

      {episode.status === "ready" && (
        // The API checks the session cookie before streaming the mp3.
        <div className={cardClass}>
          <audio
            className="w-full"
            controls
            preload="metadata"
            src={`/api/episodes/${episode.id}/audio`}
          />
        </div>
      )}
      {episode.status === "pending" && (
        <p className={mutedClass}>Being generated. Check back soon.</p>
      )}
      {episode.error && <ErrorText>{episode.error}</ErrorText>}

      {episode.sources && episode.sources.length > 0 && (
        <>
          <h2 className={headingClass}>Sources</h2>
          <ul className={`space-y-2 ${cardClass}`}>
            {episode.sources.map((s) => (
              <li key={s.url}>
                <a
                  href={s.url}
                  target="_blank"
                  rel="noreferrer"
                  className="text-orange-700 hover:underline dark:text-orange-400"
                >
                  {s.title}
                </a>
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
