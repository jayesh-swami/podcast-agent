import type { ReactNode } from "react";

export const labelClass = "mb-1.5 block text-sm font-medium";

// An input with its label above it.
export default function Field({
  label,
  className = "",
  children,
}: {
  label: string;
  className?: string;
  children: ReactNode;
}) {
  return (
    <label className={`block ${className}`}>
      <span className={labelClass}>{label}</span>
      {children}
    </label>
  );
}
