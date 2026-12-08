import type { EpisodeStatus } from "@/lib/types";

const BADGE_COLORS: Record<EpisodeStatus, string> = {
  ready: "bg-emerald-100 text-emerald-800 dark:bg-emerald-500/15 dark:text-emerald-300",
  pending:
    "bg-amber-100 text-amber-800 motion-safe:animate-pulse dark:bg-amber-500/15 dark:text-amber-300",
  failed: "bg-red-100 text-red-800 dark:bg-red-500/15 dark:text-red-300",
};

const STATUS_NAMES: Record<EpisodeStatus, string> = {
  ready: "Ready",
  pending: "In progress",
  failed: "Failed",
};

export default function StatusBadge({ status }: { status: EpisodeStatus }) {
  return (
    <span
      className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${BADGE_COLORS[status]}`}
    >
      {STATUS_NAMES[status]}
    </span>
  );
}
