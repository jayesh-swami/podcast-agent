import { useEffect } from "react";

const INTERVAL_MS = 5_000;

// Calls load once, then again every 5 s for as long as `active`.
export function usePolling(load: () => void, active: boolean) {
  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    if (!active) return;
    const timer = setInterval(load, INTERVAL_MS);
    return () => clearInterval(timer);
  }, [load, active]);
}
