import { mutedClass } from "@/components/ui/styles";

const EXAMPLES = ["Startup funding in Bengaluru", "AI regulation in Europe", "New space missions"];

// Topics to try with one click.
export default function ExampleTopics({ onPick }: { onPick: (topic: string) => void }) {
  return (
    <div className="mt-3 flex flex-wrap items-center gap-2">
      <span className={mutedClass}>Try</span>
      {EXAMPLES.map((topic) => (
        <button
          key={topic}
          type="button"
          onClick={() => onPick(topic)}
          className="cursor-pointer rounded-full border border-zinc-300 px-3 py-1 text-xs transition hover:border-orange-500 hover:text-orange-600 motion-safe:active:scale-95 dark:border-zinc-700 dark:hover:text-orange-400"
        >
          {topic}
        </button>
      ))}
    </div>
  );
}
