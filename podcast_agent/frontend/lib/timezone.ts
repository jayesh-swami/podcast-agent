import { rawTimeZones } from "@vvo/tzdb";

// The user's timezone under its current name. Browsers may report an old one: Chrome calls
// India Asia/Calcutta, tzdb calls it Asia/Kolkata. UTC if the browser doesn't know.
export function userTimezone(): string {
  const reported = Intl.DateTimeFormat().resolvedOptions().timeZone;
  const known = rawTimeZones.find((z) => z.name === reported || z.group.includes(reported));
  return known?.name ?? reported ?? "UTC";
}
