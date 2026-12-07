import type { ReactNode } from "react";

// A small uppercase label above a bold value.
export default function Stat({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div>
      <div className="text-xs font-semibold tracking-wider text-zinc-500 uppercase dark:text-zinc-400">
        {label}
      </div>
      <div className="text-lg font-semibold">{children}</div>
    </div>
  );
}
