import { useRouter } from "next/navigation";

import BriefingForm from "@/components/briefings/BriefingForm";
import { cardClass, mutedClass } from "@/components/ui/styles";
import { MAX_BRIEFINGS } from "@/lib/limits";

// The form for a new briefing, or why there can't be one more.
export default function NewBriefing({ briefingCount }: { briefingCount: number }) {
  const router = useRouter();

  return (
    <div className={cardClass}>
      <h2 className="text-lg font-semibold">New briefing</h2>
      {briefingCount < MAX_BRIEFINGS ? (
        <BriefingForm onCreated={(b) => router.push(`/briefings/${b.id}`)} />
      ) : (
        <p className={`mt-1 ${mutedClass}`}>
          You&apos;re using all {MAX_BRIEFINGS} of your briefings. Delete one below to add another.
        </p>
      )}
    </div>
  );
}
