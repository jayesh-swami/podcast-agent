"use client";

import { useRouter } from "next/navigation";

import BriefingForm from "@/components/briefings/BriefingForm";
import BriefingList from "@/components/briefings/BriefingList";
import BriefingStats from "@/components/briefings/BriefingStats";
import LatestEpisode from "@/components/episodes/LatestEpisode";
import Loading from "@/components/ui/Loading";
import PageTitle from "@/components/ui/PageTitle";
import { cardClass, headingClass } from "@/components/ui/styles";
import { useHome } from "@/hooks/useHome";

// Home: the latest episode, a form for a new briefing, then a card per briefing.
export default function HomePage() {
  const router = useRouter();
  const { briefings, episodes, reload } = useHome();

  if (briefings === null) return <Loading />;

  const latest = episodes.find((e) => e.status === "ready");
  const latestTopic = briefings.find((b) => b.id === latest?.briefing_id)?.topic;

  return (
    <>
      <PageTitle title="Your briefings">A five-minute podcast on each topic, every day</PageTitle>
      {latest && latestTopic && <LatestEpisode episode={latest} topic={latestTopic} />}
      <BriefingStats briefings={briefings} />

      <div className={cardClass}>
        <h2 className="mb-3 text-lg font-semibold">New briefing</h2>
        <BriefingForm
          briefingCount={briefings.length}
          onCreated={(b) => router.push(`/briefings/${b.id}`)}
        />
      </div>

      <h2 className={headingClass}>Topics</h2>
      <BriefingList briefings={briefings} onDeleted={reload} />
    </>
  );
}
