import { cardClass, headingClass, mutedClass } from "@/components/ui/styles";
import { siteName } from "@/lib/format";
import type { Source } from "@/lib/types";

// The articles an episode is based on.
export default function Sources({ sources }: { sources: Source[] }) {
  return (
    <>
      <h2 className={headingClass}>Sources</h2>
      <ul className={`space-y-4 ${cardClass}`}>
        {sources.map((s) => (
          <li key={s.url}>
            <a
              href={s.url}
              target="_blank"
              rel="noreferrer"
              className="font-medium hover:text-orange-600 hover:underline dark:hover:text-orange-400"
            >
              {s.title}
            </a>
            <div className={mutedClass}>{siteName(s.url)}</div>
          </li>
        ))}
      </ul>
    </>
  );
}
