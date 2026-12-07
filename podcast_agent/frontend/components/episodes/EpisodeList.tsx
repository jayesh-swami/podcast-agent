import EpisodeCard from "@/components/episodes/EpisodeCard";
import { mutedClass, staggered } from "@/components/ui/styles";
import type { Episode } from "@/lib/types";

// A briefing's episodes, in the order the API returns them (newest first).
export default function EpisodeList({ episodes }: { episodes: Episode[] }) {
  if (episodes.length === 0) {
    return <p className={mutedClass}>No episodes yet. A new one is made every day.</p>;
  }

  // The newest one you can listen to: today's may still be in the making
  const latest = episodes.find((e) => e.status === "ready");

  return (
    <div className="space-y-3">
      {episodes.map((e, i) => (
        <EpisodeCard key={e.id} episode={e} latest={e === latest} style={staggered(i)} />
      ))}
    </div>
  );
}
