import { useCallback, useState } from "react";

import { usePolling } from "@/hooks/usePolling";
import { api, errorMessage } from "@/lib/api";
import type { Briefing, Episode, EpisodeDetail } from "@/lib/types";

const LEAD_TIME_MS = 30 * 60_000; // LEAD_TIME in podcast_agent/scheduler/jobs.py

// A briefing and its episodes, kept up to date while one is being made.
export function useBriefing(id: string) {
  const [briefing, setBriefing] = useState<Briefing | null>(null);
  const [episodes, setEpisodes] = useState<Episode[]>([]);
  const [inProgress, setInProgress] = useState<EpisodeDetail | null>(null);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      const [b, e] = await Promise.all([
        api<Briefing>(`/briefings/${id}`),
        api<Episode[]>(`/briefings/${id}/episodes`),
      ]);
      const pending = e.find((episode) => episode.status === "pending");
      setInProgress(pending ? await api<EpisodeDetail>(`/episodes/${pending.id}`) : null);
      setBriefing(b);
      setEpisodes(e);
    } catch (err) {
      setError(errorMessage(err));
    }
  }, [id]);

  // Due within the scheduler's lead time: it starts the episode within the next 30 s
  const startsNow =
    briefing !== null && Date.parse(briefing.next_run_at) - Date.now() < LEAD_TIME_MS;
  const generating = startsNow || inProgress !== null;
  usePolling(load, generating);

  function retry() {
    setError("");
    load();
  }

  return { briefing, episodes, inProgress, generating, error, retry };
}
