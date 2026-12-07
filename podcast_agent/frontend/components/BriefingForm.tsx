"use client";

import { useState } from "react";

import { Button, ErrorText, Input, Select } from "@/components/ui";
import { ApiError, post } from "@/lib/api";
import { userTimezone } from "@/lib/timezone";
import type { Category } from "@/lib/types";

export default function BriefingForm({ onCreated }: { onCreated: () => void }) {
  const [topic, setTopic] = useState("");
  const [category, setCategory] = useState<Category>("general");
  const [time, setTime] = useState(fiveMinutesFromNow);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await post("/briefings", {
        topic,
        category,
        daily_time: time,
        // The browser's own timezone, so "08:00" means 08:00 where the user is.
        timezone: userTimezone(),
      });
      setTopic("");
      onCreated();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <form onSubmit={submit} className="flex flex-wrap gap-2">
        <Input
          className="min-w-0 flex-1 basis-64"
          placeholder="e.g. Startup funding announced in the last 24 hours"
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          minLength={3}
          maxLength={500}
          required
        />
        <Select
          value={category}
          onChange={(e) => setCategory(e.target.value as Category)}
          title="Which kind of sources to search"
        >
          <option value="general">General</option>
          <option value="news">News</option>
          <option value="finance">Finance</option>
        </Select>
        <Input type="time" value={time} onChange={(e) => setTime(e.target.value)} required />
        <Button disabled={busy}>Add</Button>
      </form>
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
