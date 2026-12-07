"use client";

import { useEffect, useState } from "react";

import CategorySwitch from "@/components/briefings/CategorySwitch";
import ExampleTopics from "@/components/briefings/ExampleTopics";
import Button from "@/components/ui/Button";
import ErrorText from "@/components/ui/ErrorText";
import Input from "@/components/ui/Input";
import { errorMessage, post } from "@/lib/api";
import { fiveMinutesFromNow } from "@/lib/format";
import { userTimezone } from "@/lib/timezone";
import type { Briefing, Category } from "@/lib/types";

// A new briefing: topic, category and time.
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
      setError(errorMessage(err));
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
        <CategorySwitch value={category} onChange={setCategory} />
        <Input type="time" value={time} onChange={(e) => setTime(e.target.value)} required />
        <Button disabled={busy} className="grow">
          {busy ? "Adding…" : "Add"}
        </Button>
      </form>
      <ExampleTopics
        onPick={(example) => {
          setTopic(example.topic);
          setCategory(example.category);
        }}
      />
      {error && <ErrorText>{error}</ErrorText>}
    </>
  );
}
