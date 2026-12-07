import type { CSSProperties } from "react";

// A range input in the player's white. Its looks, "slider", are in globals.css.
export default function Slider({
  label,
  valueText,
  value,
  max,
  onChange,
  className = "",
}: {
  label: string;
  valueText: string; // what a screen reader says for the value
  value: number;
  max: number;
  onChange: (value: number) => void;
  className?: string;
}) {
  return (
    <input
      type="range"
      aria-label={label}
      aria-valuetext={valueText}
      className={`slider ${className}`}
      style={{ "--filled": `${max ? (value / max) * 100 : 0}%` } as CSSProperties}
      min={0}
      max={max}
      step="any"
      value={value}
      onChange={(e) => onChange(Number(e.target.value))}
    />
  );
}
