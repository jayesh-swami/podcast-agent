"use client";

import { useParams } from "next/navigation";

import EpisodeProgress from "@/components/episodes/EpisodeProgress";
import Sources from "@/components/episodes/Sources";
import BackLink from "@/components/layout/BackLink";
import ErrorPage from "@/components/layout/ErrorPage";
import Player from "@/components/player/Player";
import ErrorText from "@/components/ui/ErrorText";
import Loading from "@/components/ui/Loading";
import PageTitle from "@/components/ui/PageTitle";
import { cardClass, headingClass } from "@/components/ui/styles";
import { useEpisode } from "@/hooks/useEpisode";
import { usePageTitle } from "@/hooks/usePageTitle";
import { formatDate } from "@/lib/format";

// /episodes/42: the folder name [id] makes "42" available as params.id.
// The email for a new episode links here.
export default function EpisodePage() {
  const { id } = useParams<{ id: string }>();
  const { episode, briefing, error, retry } = useEpisode(id);
  usePageTitle(briefing?.topic);

  if (error && !episode) return <ErrorPage message={error} onRetry={retry} />;
  if (!episode || !briefing) return <Loading />;

  return (
    <>
      <BackLink href={`/briefings/${briefing.id}`}>All episodes</BackLink>
      <PageTitle title={briefing.topic}>{formatDate(episode.episode_date)}</PageTitle>

      {/* The API checks the session cookie before it sends the mp3 */}
      {episode.status === "ready" && <Player src={`/api/episodes/${episode.id}/audio`} />}
      {episode.status === "pending" && <EpisodeProgress episode={episode} />}
      {episode.status === "failed" && (
        <ErrorText>
          We couldn&apos;t make this episode. The next one comes at its usual time.
        </ErrorText>
      )}

      {episode.sources && episode.sources.length > 0 && <Sources sources={episode.sources} />}
      {episode.script && (
        <>
          <h2 className={headingClass}>Script</h2>
          <p className={`leading-relaxed whitespace-pre-wrap ${cardClass}`}>{episode.script}</p>
        </>
      )}
    </>
  );
}
