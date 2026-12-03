"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { ErrorText, StatusBadge, headingClass, mutedClass } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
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
  if (!episode) return <p className={mutedClass}>Loading…</p>;

  return (
    <>
      <Link href={`/briefings/${episode.briefing_id}`} className={`${mutedClass} hover:underline`}>
        ← All episodes of this briefing
      </Link>
      <div className="mt-4 flex items-center gap-3">
        <h1 className="text-2xl font-semibold">Episode for {episode.episode_date}</h1>
        <StatusBadge status={episode.status} />
      </div>

      {episode.status === "ready" && (
        // The API checks the session cookie before streaming the mp3.
        <audio
          className="mt-5 w-full"
          controls
          preload="metadata"
          src={`/api/episodes/${episode.id}/audio`}
        />
      )}
      {episode.status === "pending" && (
        <p className={`mt-4 ${mutedClass}`}>Being generated. Check back soon.</p>
      )}
      {episode.error && <ErrorText>{episode.error}</ErrorText>}

      {episode.sources && episode.sources.length > 0 && (
        <>
          <h2 className={headingClass}>Sources</h2>
          <ul className="list-disc space-y-1 pl-5">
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
          <p className="leading-relaxed whitespace-pre-wrap">{episode.script}</p>
        </>
      )}
    </>
  );
}
