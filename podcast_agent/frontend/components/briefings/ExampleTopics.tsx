import { mutedClass } from "@/components/ui/styles";
import type { Category } from "@/lib/types";

type Example = { topic: string; category: Category };

const EXAMPLES: Example[] = [
  { topic: "Startup funding in Bengaluru", category: "finance" },
  { topic: "AI regulation in Europe", category: "news" },
  { topic: "New space missions", category: "general" },
];

// Topics to try with one click.
export default function ExampleTopics({ onPick }: { onPick: (example: Example) => void }) {
  return (
    <div className="mt-3 flex flex-wrap items-center gap-2">
      <span className={mutedClass}>Try</span>
      {EXAMPLES.map((example) => (
        <button
          key={example.topic}
          type="button"
          onClick={() => onPick(example)}
          className="cursor-pointer rounded-full border border-zinc-300 px-3 py-1 text-xs transition hover:border-orange-500 hover:text-orange-600 motion-safe:active:scale-95 dark:border-zinc-700 dark:hover:text-orange-400"
        >
          {example.topic}
        </button>
      ))}
    </div>
  );
}
