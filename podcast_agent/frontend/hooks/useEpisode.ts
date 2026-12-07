import { useCallback, useState } from "react";

import { usePolling } from "@/hooks/usePolling";
import { api, errorMessage } from "@/lib/api";
import type { Briefing, EpisodeDetail } from "@/lib/types";

// An episode and its briefing, kept up to date while the episode is being made.
export function useEpisode(id: string) {
  const [episode, setEpisode] = useState<EpisodeDetail | null>(null);
  const [briefing, setBriefing] = useState<Briefing | null>(null);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      const e = await api<EpisodeDetail>(`/episodes/${id}`);
      setBriefing(await api<Briefing>(`/briefings/${e.briefing_id}`));
      setEpisode(e);
    } catch (err) {
      setError(errorMessage(err));
    }
  }, [id]);

  usePolling(load, episode?.status === "pending");

  function retry() {
    setError("");
    load();
  }

  return { episode, briefing, error, retry };
}
