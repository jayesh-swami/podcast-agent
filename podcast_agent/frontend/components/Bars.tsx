// The logo's bars, bouncing while something is going on.
const HEIGHTS = ["h-1/2", "h-4/5", "h-full", "h-3/5", "h-2/5"];

export default function Bars({ moving, className = "" }: { moving: boolean; className?: string }) {
  return (
    <div className={`flex items-center gap-1 ${className}`} aria-hidden>
      {HEIGHTS.map((height, i) => (
        <span
          key={i}
          className={`w-1 rounded-full bg-current ${height} ${moving ? "motion-safe:animate-bars" : ""}`}
          style={{ animationDelay: `${i * -200}ms` }}
        />
      ))}
    </div>
  );
}
