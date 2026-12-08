import Icon from "@/components/ui/Icon";
import { mutedClass } from "@/components/ui/styles";

// What the workers have done so far. The last one is still going on.
export default function EpisodeSteps({ steps }: { steps: string[] }) {
  return (
    <ul className="mt-4 space-y-2">
      {steps.map((step, i) => {
        const current = i === steps.length - 1;
        return (
          <li key={i} className={`flex gap-3 motion-safe:animate-rise ${current ? "text-sm" : mutedClass}`}>
            <span className="grid h-5 w-4 shrink-0 place-items-center">
              {current ? (
                <span className="size-2 rounded-full bg-orange-500 motion-safe:animate-pulse" />
              ) : (
                <Icon name="check" className="size-4 text-emerald-600 dark:text-emerald-400" />
              )}
            </span>
            <span className="min-w-0 wrap-break-word">{step}</span>
          </li>
        );
      })}
    </ul>
  );
}
