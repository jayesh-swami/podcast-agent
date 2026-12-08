import EpisodeSteps from "@/components/episodes/EpisodeSteps";
import Bars from "@/components/ui/Bars";
import { cardClass, mutedClass } from "@/components/ui/styles";
import type { EpisodeDetail } from "@/lib/types";

const STAGES = ["Researching and writing", "Recording", "Ready"];

// Where an episode is in the pipeline. null: the scheduler hasn't started it yet. The
// script is saved at the end of the first stage, so it tells the first two apart.
export default function EpisodeProgress({ episode }: { episode: EpisodeDetail | null }) {
  const current = episode?.script ? 1 : 0;

  return (
    <div className={cardClass} role="status">
      <div className="flex items-center gap-3">
        <Bars moving className="h-6 text-orange-600 dark:text-orange-400" />
        <div>
          <div className="font-semibold">Making your episode</div>
          {episode?.error && (
            <div className={mutedClass}>
              It hit a problem. We&apos;ll try again in a few minutes.
            </div>
          )}
        </div>
      </div>
      <ol className="mt-4 grid grid-cols-3 gap-2">
        {STAGES.map((stage, i) => (
          <li key={stage} aria-current={i === current ? "step" : undefined}>
            <div className={`h-1.5 rounded-full transition-colors duration-500 ${barColor(i, current)}`} />
            <div className={`mt-2 text-sm ${i === current ? "font-semibold" : mutedClass}`}>{stage}</div>
          </li>
        ))}
      </ol>
      <EpisodeSteps steps={episode?.steps.length ? episode.steps : ["Getting started"]} />
    </div>
  );
}

function barColor(stage: number, current: number) {
  if (stage < current) return "bg-emerald-500";
  if (stage === current) return "bg-orange-500 motion-safe:animate-pulse";
  return "bg-zinc-200 dark:bg-zinc-800";
}
