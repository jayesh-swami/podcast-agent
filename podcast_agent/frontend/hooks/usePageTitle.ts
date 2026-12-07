import { useEffect } from "react";

const SITE = "Daily Briefings";

// The text in the browser's tab: "AI regulation in Europe · Daily Briefings".
export function usePageTitle(title: string | undefined) {
  useEffect(() => {
    document.title = title ? `${title} · ${SITE}` : SITE;
    return () => {
      document.title = SITE;
    };
  }, [title]);
}
