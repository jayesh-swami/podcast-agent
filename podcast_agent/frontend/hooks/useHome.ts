import { useCallback, useEffect, useState } from "react";

import { api, errorMessage } from "@/lib/api";
import type { Briefing, Episode } from "@/lib/types";

// The user's briefings and newest episodes. api() sends signed-out users to /login.
export function useHome() {
  const [briefings, setBriefings] = useState<Briefing[] | null>(null);
  const [episodes, setEpisodes] = useState<Episode[]>([]);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      const [b, e] = await Promise.all([
        api<Briefing[]>("/briefings"),
        api<Episode[]>("/episodes"), // newest first
      ]);
      setBriefings(b);
      setEpisodes(e);
    } catch (err) {
      setError(errorMessage(err));
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  function retry() {
    setError("");
    load();
  }

  return { briefings, episodes, error, reload: load, retry };
}
