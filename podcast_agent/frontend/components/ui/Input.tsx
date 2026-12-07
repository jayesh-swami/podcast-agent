import type { InputHTMLAttributes } from "react";

export default function Input({ className = "", ...props }: InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={`rounded-xl border border-zinc-300 bg-white px-4 py-2.5 transition outline-none focus:border-orange-500 focus:ring-3 focus:ring-orange-500/20 dark:border-zinc-700 dark:bg-zinc-950 ${className}`}
      {...props}
    />
  );
}
