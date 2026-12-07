import { useCallback, useEffect, useState } from "react";

import { api } from "@/lib/api";
import type { Briefing, Episode } from "@/lib/types";

// The user's briefings and newest episodes. api() sends signed-out users to /login.
export function useHome() {
  const [briefings, setBriefings] = useState<Briefing[] | null>(null);
  const [episodes, setEpisodes] = useState<Episode[]>([]);

  const load = useCallback(async () => {
    const [b, e] = await Promise.all([
      api<Briefing[]>("/briefings"),
      api<Episode[]>("/episodes"), // newest first
    ]);
    setBriefings(b);
    setEpisodes(e);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return { briefings, episodes, reload: load };
}
