// Tailwind classes that several components share.

export const cardClass =
  "rounded-2xl border border-zinc-200 bg-white p-4 motion-safe:animate-rise dark:border-zinc-800 dark:bg-zinc-900";
// A card that is a link: lifts on hover.
export const linkCardClass = `${cardClass} flex items-center gap-4 transition hover:border-orange-500 hover:shadow-md motion-safe:hover:-translate-y-0.5 dark:hover:border-orange-500`;
export const mutedClass = "text-sm text-zinc-500 dark:text-zinc-400";
export const headingClass = "mt-8 mb-3 text-lg font-semibold";

// Makes the cards of a list come in one after another.
export const staggered = (index: number) => ({ animationDelay: `${Math.min(index, 8) * 60}ms` });
