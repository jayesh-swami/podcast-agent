import BriefingCard from "@/components/briefings/BriefingCard";
import { mutedClass, staggered } from "@/components/ui/styles";
import type { Briefing } from "@/lib/types";

// One card per briefing.
export default function BriefingList({
  briefings,
  onDeleted,
}: {
  briefings: Briefing[];
  onDeleted: () => void;
}) {
  if (briefings.length === 0) {
    return <p className={mutedClass}>No briefings yet. Add a topic above.</p>;
  }

  return (
    <div className="space-y-3">
      {briefings.map((b, i) => (
        <BriefingCard key={b.id} briefing={b} onDeleted={onDeleted} style={staggered(i)} />
      ))}
    </div>
  );
}
