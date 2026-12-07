import IconSquare from "@/components/ui/IconSquare";
import Stat from "@/components/ui/Stat";
import { cardClass } from "@/components/ui/styles";
import { formatNextRun } from "@/lib/format";
import type { Briefing } from "@/lib/types";

const MAX_BRIEFINGS = 3; // MAX_BRIEFINGS_PER_USER in podcast_agent/api/constants.py

const statCardClass = `flex flex-col gap-3 sm:flex-row sm:items-center ${cardClass}`;

// How many briefings the user has, and when the next episode comes.
export default function BriefingStats({ briefings }: { briefings: Briefing[] }) {
  const nextRun = briefings.map((b) => b.next_run_at).sort()[0];

  return (
    <div className="mb-3 grid grid-cols-2 gap-3">
      <div className={statCardClass}>
        <IconSquare icon="headphones" />
        <Stat label="Briefings">
          {briefings.length} of {MAX_BRIEFINGS}
        </Stat>
      </div>
      <div className={statCardClass}>
        <IconSquare icon="clock" />
        <Stat label="Next episode">{nextRun ? formatNextRun(nextRun) : "None yet"}</Stat>
      </div>
    </div>
  );
}
