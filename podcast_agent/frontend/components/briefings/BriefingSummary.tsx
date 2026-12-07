import DeleteBriefing from "@/components/briefings/DeleteBriefing";
import IconSquare from "@/components/ui/IconSquare";
import Stat from "@/components/ui/Stat";
import { cardClass } from "@/components/ui/styles";
import { CATEGORIES } from "@/lib/categories";
import { formatNextRun, formatTime } from "@/lib/format";
import type { Briefing } from "@/lib/types";

// The card at the top of a briefing's page.
export default function BriefingSummary({
  briefing,
  onDeleted,
}: {
  briefing: Briefing;
  onDeleted: () => void;
}) {
  const { icon, color } = CATEGORIES[briefing.category];

  return (
    <div className={`flex items-center gap-6 ${cardClass}`}>
      <div className="hidden sm:block">
        <IconSquare icon={icon} color={color} />
      </div>
      <Stat label="Daily at">{formatTime(briefing.daily_time)}</Stat>
      <Stat label="Next episode">{formatNextRun(briefing.next_run_at)}</Stat>
      <div className="ml-auto">
        <DeleteBriefing briefing={briefing} onDeleted={onDeleted} />
      </div>
    </div>
  );
}
