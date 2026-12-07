import type { ReactNode } from "react";

// The player's small buttons: see-through until you point at one.
export default function RoundButton({
  label,
  className,
  onClick,
  children,
}: {
  label: string; // for screen readers
  className: string;
  onClick: () => void;
  children: ReactNode;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={label}
      className={`cursor-pointer rounded-full text-sm font-semibold transition hover:bg-white/20 motion-safe:active:scale-90 ${className}`}
    >
      {children}
    </button>
  );
}
