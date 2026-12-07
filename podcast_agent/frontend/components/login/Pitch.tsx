import Bars from "@/components/ui/Bars";
import Icon from "@/components/ui/Icon";
import { staggered } from "@/components/ui/styles";

const STEPS = [
  "Pick a topic and a time",
  "An agent researches it",
  "Get your episode every day",
];

// What the app does, for someone who sees it for the first time.
export default function Pitch() {
  return (
    <div>
      <Bars moving className="mb-6 h-12 text-orange-600 dark:text-orange-500" />
      <h1 className="text-4xl font-bold tracking-tight text-balance">
        Your topic, as a <span className="text-orange-600 dark:text-orange-500">daily podcast</span>
      </h1>
      <ul className="mt-6 space-y-3">
        {STEPS.map((step, i) => (
          <li key={step} className="flex items-center gap-3 motion-safe:animate-rise" style={staggered(i)}>
            <span className="rounded-lg bg-zinc-200/70 p-1.5 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-300">
              <Icon name="check" className="size-4" />
            </span>
            {step}
          </li>
        ))}
      </ul>
    </div>
  );
}
