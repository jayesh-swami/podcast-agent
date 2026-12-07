"use client";

import { useParams, useRouter } from "next/navigation";

import BriefingSummary from "@/components/briefings/BriefingSummary";
import EpisodeList from "@/components/episodes/EpisodeList";
import EpisodeProgress from "@/components/episodes/EpisodeProgress";
import BackLink from "@/components/layout/BackLink";
import ErrorPage from "@/components/layout/ErrorPage";
import Loading from "@/components/ui/Loading";
import PageTitle from "@/components/ui/PageTitle";
import { headingClass } from "@/components/ui/styles";
import { useBriefing } from "@/hooks/useBriefing";
import { usePageTitle } from "@/hooks/usePageTitle";
import { CATEGORIES } from "@/lib/categories";

// /briefings/7: one briefing and its episodes, newest first. Like /episodes/[id],
// the folder name [id] makes "7" available as params.id.
export default function BriefingPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const { briefing, episodes, inProgress, generating, error, retry } = useBriefing(id);
  usePageTitle(briefing?.topic);

  // Once the page is loaded, one failed check isn't worth replacing it with an error
  if (error && !briefing) return <ErrorPage message={error} onRetry={retry} />;
  if (!briefing) return <Loading />;

  return (
    <>
      <BackLink href="/">All briefings</BackLink>
      <PageTitle title={briefing.topic}>
        {CATEGORIES[briefing.category].label} · {briefing.timezone}
      </PageTitle>
      <BriefingSummary briefing={briefing} onDeleted={() => router.push("/")} />
      {generating && (
        <div className="mt-3">
          <EpisodeProgress episode={inProgress} />
        </div>
      )}

      <h2 className={headingClass}>Episodes</h2>
      <EpisodeList episodes={episodes} />
    </>
  );
}
