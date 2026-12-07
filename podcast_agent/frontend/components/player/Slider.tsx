// A range input in the player's white: the same look in every browser.
const sliderClass =
  "h-1.5 cursor-pointer appearance-none rounded-full bg-white/30 bg-no-repeat " +
  "[&::-webkit-slider-thumb]:size-4 [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-white " +
  "[&::-moz-range-thumb]:size-4 [&::-moz-range-thumb]:rounded-full [&::-moz-range-thumb]:border-none [&::-moz-range-thumb]:bg-white";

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
      className={`${sliderClass} ${className}`}
      // The part left of the thumb; CSS has no selector for it that every browser knows
      style={{
        backgroundImage: "linear-gradient(white, white)",
        backgroundSize: `${max ? (value / max) * 100 : 0}% 100%`,
      }}
      min={0}
      max={max}
      step="any"
      value={value}
      onChange={(e) => onChange(Number(e.target.value))}
    />
  );
}
