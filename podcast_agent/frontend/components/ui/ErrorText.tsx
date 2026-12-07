import type { ReactNode } from "react";

export default function ErrorText({ children }: { children: ReactNode }) {
  return (
    <p
      role="alert"
      className="mt-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800 motion-safe:animate-rise dark:border-red-500/30 dark:bg-red-500/10 dark:text-red-300"
    >
      {children}
    </p>
  );
}
