// "2026-12-04" -> "Friday, 4 December", in the browser's language
export function formatDate(date: string) {
  return new Date(`${date}T00:00`).toLocaleDateString(undefined, {
    weekday: "long",
    day: "numeric",
    month: "long",
  });
}

// "08:00:00" -> "08:00" or "08:00 am", the way the browser's language writes it
export function formatTime(time: string) {
  return new Date(`2000-01-01T${time}`).toLocaleTimeString(undefined, {
    hour: "2-digit",
    minute: "2-digit",
  });
}

// 75.3 seconds -> "1:15"
export function formatDuration(seconds: number) {
  return `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`;
}

// A UTC moment -> "Fri 08:00", in the browser's timezone
export function formatNextRun(iso: string) {
  return new Date(iso).toLocaleString(undefined, {
    weekday: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
}

// The default time of a new briefing, "08:05": soon enough that the first episode is made right away (the
// scheduler starts 30 minutes ahead), late enough to still be ahead when submitted.
export function fiveMinutesFromNow() {
  const t = new Date(Date.now() + 5 * 60_000);
  return `${String(t.getHours()).padStart(2, "0")}:${String(t.getMinutes()).padStart(2, "0")}`;
}

// "https://www.example.com/news/1" -> "example.com"
export function siteName(url: string) {
  return URL.canParse(url) ? new URL(url).hostname.replace(/^www\./, "") : url;
}
