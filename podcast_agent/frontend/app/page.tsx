"use client";

import BriefingList from "@/components/briefings/BriefingList";
import BriefingStats from "@/components/briefings/BriefingStats";
import NewBriefing from "@/components/briefings/NewBriefing";
import LatestEpisode from "@/components/episodes/LatestEpisode";
import ErrorPage from "@/components/layout/ErrorPage";
import Loading from "@/components/ui/Loading";
import PageTitle from "@/components/ui/PageTitle";
import { headingClass } from "@/components/ui/styles";
import { useHome } from "@/hooks/useHome";

// Home: the latest episode, a form for a new briefing, then a card per briefing.
export default function HomePage() {
  const { briefings, episodes, error, reload, retry } = useHome();

  // Once the page is loaded, one failed check isn't worth replacing it with an error
  if (error && !briefings) return <ErrorPage message={error} onRetry={retry} />;
  if (!briefings) return <Loading />;

  const latest = episodes.find((e) => e.status === "ready");
  const latestTopic = briefings.find((b) => b.id === latest?.briefing_id)?.topic;

  return (
    <>
      <PageTitle title="Your briefings">Each one is a five-minute podcast, every day</PageTitle>
      {latest && latestTopic && <LatestEpisode episode={latest} topic={latestTopic} />}
      <BriefingStats briefings={briefings} />

      <NewBriefing briefingCount={briefings.length} />

      <h2 className={headingClass}>All briefings</h2>
      <BriefingList briefings={briefings} onDeleted={reload} />
    </>
  );
}
