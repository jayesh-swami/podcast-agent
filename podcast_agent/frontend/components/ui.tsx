// The few styled building blocks every page shares, so the Tailwind classes live in one place.
import type { ButtonHTMLAttributes, InputHTMLAttributes, SelectHTMLAttributes } from "react";

import type { EpisodeStatus } from "@/lib/types";

export function Input({ className = "", ...props }: InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={`rounded-md border border-zinc-300 bg-white px-3 py-2 outline-none focus:border-orange-600 dark:border-zinc-700 dark:bg-zinc-900 ${className}`}
      {...props}
    />
  );
}

export function Select({ className = "", ...props }: SelectHTMLAttributes<HTMLSelectElement>) {
  return (
    <select
      className={`rounded-md border border-zinc-300 bg-white px-3 py-2 outline-none focus:border-orange-600 dark:border-zinc-700 dark:bg-zinc-900 ${className}`}
      {...props}
    />
  );
}

export function Button({ className = "", ...props }: ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      className={`rounded-md bg-orange-600 px-4 py-2 font-medium text-white hover:bg-orange-700 disabled:opacity-60 ${className}`}
      {...props}
    />
  );
}

export function LinkButton({ className = "", ...props }: ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      type="button"
      className={`text-sm text-zinc-500 underline hover:text-zinc-800 dark:hover:text-zinc-200 ${className}`}
      {...props}
    />
  );
}

const BADGE_COLORS: Record<EpisodeStatus, string> = {
  ready: "border-green-600 text-green-700 dark:text-green-400",
  pending: "border-amber-500 text-amber-700 dark:text-amber-400",
  failed: "border-red-600 text-red-700 dark:text-red-400",
};

export function StatusBadge({ status }: { status: EpisodeStatus }) {
  return (
    <span className={`rounded-full border px-2 py-0.5 text-xs ${BADGE_COLORS[status]}`}>
      {status}
    </span>
  );
}

export function ErrorText({ children }: { children: React.ReactNode }) {
  return <p className="mt-2 text-sm text-red-600 dark:text-red-400">{children}</p>;
}

// A bordered list where each row is a <li>.
export const listClass =
  "divide-y divide-zinc-200 rounded-lg border border-zinc-200 bg-white dark:divide-zinc-800 dark:border-zinc-800 dark:bg-zinc-900";
export const rowClass = "flex items-center justify-between gap-3 px-4 py-3";
export const mutedClass = "text-sm text-zinc-500";
export const headingClass = "mt-8 mb-3 font-semibold";
