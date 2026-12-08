// Mirrors podcast_agent/api/schema.py

export type User = { id: number; email: string };

// Which kind of sources the research searches (Tavily's search topics)
export type Category = "news" | "finance" | "general";

export type Briefing = {
  id: number;
  topic: string;
  category: Category;
  daily_time: string; // "08:00:00", local to `timezone`
  timezone: string;
  next_run_at: string; // ISO, UTC
  created_at: string;
};

export type EpisodeStatus = "pending" | "ready" | "failed";

export type Episode = {
  id: number;
  briefing_id: number;
  episode_date: string; // "2026-12-04"
  status: EpisodeStatus;
  created_at: string;
};

export type Source = { title: string; url: string; published?: string };

export type EpisodeDetail = Episode & {
  steps: string[]; // what the workers have done so far, in words
  script: string | null;
  sources: Source[] | null;
  error: string | null;
};
