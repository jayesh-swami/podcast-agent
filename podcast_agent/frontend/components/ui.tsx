// The few styled building blocks every page shares, so the Tailwind classes live in one place.
import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode } from "react";

import Icon, { type IconName } from "@/components/Icon";
import type { EpisodeStatus } from "@/lib/types";

export function Input({ className = "", ...props }: InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={`rounded-xl border border-zinc-300 bg-white px-4 py-2.5 transition outline-none focus:border-orange-500 focus:ring-3 focus:ring-orange-500/20 dark:border-zinc-700 dark:bg-zinc-950 ${className}`}
      {...props}
    />
  );
}

const BUTTON_COLORS = {
  orange: "bg-orange-600 text-white hover:bg-orange-700",
  red: "bg-red-600 text-white hover:bg-red-700",
  grey: "bg-zinc-100 hover:bg-zinc-200 dark:bg-zinc-800 dark:hover:bg-zinc-700",
};

export function Button({
  className = "",
  color = "orange",
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { color?: keyof typeof BUTTON_COLORS }) {
  return (
    <button
      className={`cursor-pointer rounded-xl px-5 py-2.5 font-semibold transition disabled:opacity-60 motion-safe:active:scale-95 ${BUTTON_COLORS[color]} ${className}`}
      {...props}
    />
  );
}

export function LinkButton({ className = "", ...props }: ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      type="button"
      className={`cursor-pointer text-sm underline transition hover:text-orange-600 dark:hover:text-orange-400 ${mutedClass} ${className}`}
      {...props}
    />
  );
}

// The top of a page: a big title and a grey line under it.
export function PageTitle({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="mb-6">
      <h1 className="text-3xl font-bold tracking-tight text-balance">{title}</h1>
      <p className={`mt-1 ${mutedClass}`}>{children}</p>
    </div>
  );
}

// A small uppercase label above a bold value.
export function Stat({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div>
      <div className="text-xs font-semibold tracking-wider text-zinc-500 uppercase dark:text-zinc-400">
        {label}
      </div>
      <div className="text-lg font-semibold">{children}</div>
    </div>
  );
}

const GREY = "bg-zinc-100 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-300";

// An icon on a soft-colored square.
export function IconSquare({ icon, color = GREY }: { icon: IconName; color?: string }) {
  return (
    <div className={`grid size-11 shrink-0 place-items-center rounded-xl ${color}`}>
      <Icon name={icon} />
    </div>
  );
}

export function LatestTag() {
  return (
    <span className="rounded-full bg-orange-600/10 px-2.5 py-0.5 text-xs font-semibold text-orange-700 dark:bg-orange-400/15 dark:text-orange-400">
      Latest
    </span>
  );
}

const BADGE_COLORS: Record<EpisodeStatus, string> = {
  ready: "bg-emerald-100 text-emerald-800 dark:bg-emerald-500/15 dark:text-emerald-300",
  pending:
    "bg-amber-100 text-amber-800 motion-safe:animate-pulse dark:bg-amber-500/15 dark:text-amber-300",
  failed: "bg-red-100 text-red-800 dark:bg-red-500/15 dark:text-red-300",
};

const STATUS_NAMES: Record<EpisodeStatus, string> = {
  ready: "Ready",
  pending: "Being made",
  failed: "Failed",
};

export function StatusBadge({ status }: { status: EpisodeStatus }) {
  return (
    <span
      className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${BADGE_COLORS[status]}`}
    >
      {STATUS_NAMES[status]}
    </span>
  );
}

export function ErrorText({ children }: { children: ReactNode }) {
  return (
    <p
      role="alert"
      className="mt-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800 motion-safe:animate-rise dark:border-red-500/30 dark:bg-red-500/10 dark:text-red-300"
    >
      {children}
    </p>
  );
}

// Grey blocks in the place of cards that are still loading.
export function Loading() {
  return (
    <div className="space-y-3 motion-safe:animate-pulse" role="status" aria-label="Loading">
      <div className="h-10 w-1/2 rounded-xl bg-zinc-200 dark:bg-zinc-800" />
      <div className="h-28 rounded-2xl bg-zinc-200 dark:bg-zinc-800" />
      <div className="h-28 rounded-2xl bg-zinc-200 dark:bg-zinc-800" />
    </div>
  );
}

export const cardClass =
  "rounded-2xl border border-zinc-200 bg-white p-4 motion-safe:animate-rise dark:border-zinc-800 dark:bg-zinc-900";
// A card that is a link: lifts on hover.
export const linkCardClass = `${cardClass} flex items-center gap-4 transition hover:border-orange-500 hover:shadow-md motion-safe:hover:-translate-y-0.5 dark:hover:border-orange-500`;
export const mutedClass = "text-sm text-zinc-500 dark:text-zinc-400";
export const headingClass = "mt-8 mb-3 text-lg font-semibold";

// Makes the cards of a list come in one after another.
export const staggered = (index: number) => ({ animationDelay: `${Math.min(index, 8) * 60}ms` });
