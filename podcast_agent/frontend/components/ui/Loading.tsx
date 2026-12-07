// Grey blocks in the place of cards that are still loading.
export default function Loading() {
  return (
    <div className="space-y-3 motion-safe:animate-pulse" role="status" aria-label="Loading">
      <div className="h-10 w-1/2 rounded-xl bg-zinc-200 dark:bg-zinc-800" />
      <div className="h-28 rounded-2xl bg-zinc-200 dark:bg-zinc-800" />
      <div className="h-28 rounded-2xl bg-zinc-200 dark:bg-zinc-800" />
    </div>
  );
}
