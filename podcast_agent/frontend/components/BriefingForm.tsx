"use client";

import { useEffect, useState } from "react";

import { Button, ErrorText, Input, mutedClass } from "@/components/ui";
import { ApiError, post } from "@/lib/api";
import { CATEGORIES } from "@/lib/categories";
import { userTimezone } from "@/lib/timezone";
import type { Briefing, Category } from "@/lib/types";

const EXAMPLES: { topic: string; category: Category }[] = [
  { topic: "Startup funding in Bengaluru", category: "finance" },
  { topic: "AI regulation in Europe", category: "news" },
  { topic: "New space missions", category: "general" },
];

export default function BriefingForm({
  briefingCount,
  onCreated,
}: {
  briefingCount: number;
  onCreated: (briefing: Briefing) => void;
}) {
  const [topic, setTopic] = useState("");
  const [category, setCategory] = useState<Category>("general");
  const [time, setTime] = useState(fiveMinutesFromNow);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // "You've used all 3" is no longer true once one is deleted
  useEffect(() => setError(""), [briefingCount]);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const briefing = await post<Briefing>("/briefings", {
        topic,
        category,
        daily_time: time,
        // The browser's own timezone, so "08:00" means 08:00 where the user is.
        timezone: userTimezone(),
      });
      onCreated(briefing);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <form onSubmit={submit} className="flex flex-wrap gap-3">
        <Input
          className="w-full"
          placeholder="e.g. Startup funding announced in the last 24 hours"
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          minLength={3}
          maxLength={500}
          required
        />
        {/* Radio buttons drawn as one switch: the checked one is filled */}
        <div className="flex gap-1 rounded-xl border border-zinc-300 p-1 dark:border-zinc-700">
          {Object.entries(CATEGORIES).map(([value, { label }]) => (
            <label
              key={value}
              className="cursor-pointer rounded-lg px-3 py-1.5 text-sm font-medium transition has-checked:bg-zinc-900 has-checked:text-white dark:has-checked:bg-zinc-100 dark:has-checked:text-zinc-900 has-focus-visible:ring-3 has-focus-visible:ring-orange-500/40"
            >
              <input
                type="radio"
                name="category"
                className="sr-only"
                checked={category === value}
                onChange={() => setCategory(value as Category)}
              />
              {label}
            </label>
          ))}
        </div>
        <Input type="time" value={time} onChange={(e) => setTime(e.target.value)} required />
        <Button disabled={busy} className="grow">
          {busy ? "Adding…" : "Add"}
        </Button>
      </form>
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <span className={mutedClass}>Try</span>
        {EXAMPLES.map((example) => (
          <button
            key={example.topic}
            type="button"
            onClick={() => {
              setTopic(example.topic);
              setCategory(example.category);
            }}
            className="cursor-pointer rounded-full border border-zinc-300 px-3 py-1 text-xs transition hover:border-orange-500 hover:text-orange-600 motion-safe:active:scale-95 dark:border-zinc-700 dark:hover:text-orange-400"
          >
            {example.topic}
          </button>
        ))}
      </div>
      {error && <ErrorText>{error}</ErrorText>}
    </>
  );
}

// The default time: soon enough that the first episode is made right away (the
// scheduler starts 30 minutes ahead), late enough to still be ahead when submitted.
function fiveMinutesFromNow() {
  const t = new Date(Date.now() + 5 * 60_000);
  return `${String(t.getHours()).padStart(2, "0")}:${String(t.getMinutes()).padStart(2, "0")}`;
}
