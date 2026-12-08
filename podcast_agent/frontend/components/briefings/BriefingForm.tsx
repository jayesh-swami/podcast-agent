"use client";

import { useState } from "react";

import ExampleTopics from "@/components/briefings/ExampleTopics";
import Button from "@/components/ui/Button";
import ErrorText from "@/components/ui/ErrorText";
import Field from "@/components/ui/Field";
import Input from "@/components/ui/Input";
import { errorMessage, post } from "@/lib/api";
import { fiveMinutesFromNow } from "@/lib/format";
import { userTimezone } from "@/lib/timezone";
import type { Briefing } from "@/lib/types";

// A new briefing: topic and time.
export default function BriefingForm({
  onCreated,
}: {
  onCreated: (briefing: Briefing) => void;
}) {
  const [topic, setTopic] = useState("");
  const [time, setTime] = useState(fiveMinutesFromNow);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const briefing = await post<Briefing>("/briefings", {
        topic,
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
      <form onSubmit={submit} className="mt-3 flex flex-wrap items-end gap-3">
        <Field label="Topic" className="w-full sm:w-auto sm:flex-1">
          <Input
            className="w-full"
            placeholder="e.g. Startup funding announced in the last 24 hours"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            minLength={3}
            maxLength={500}
            required
          />
        </Field>
        <Field label="Arrives daily at">
          <Input type="time" value={time} onChange={(e) => setTime(e.target.value)} required />
        </Field>
        <Button disabled={busy} className="grow sm:grow-0">
          {busy ? "Adding…" : "Add"}
        </Button>
      </form>
      <ExampleTopics onPick={setTopic} />
      {error && <ErrorText>{error}</ErrorText>}
    </>
  );
}
