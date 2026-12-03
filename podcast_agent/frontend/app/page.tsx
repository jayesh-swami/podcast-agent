"use client";

import { useCallback, useEffect, useState } from "react";

import BriefingForm from "@/components/BriefingForm";
import BriefingTiles from "@/components/BriefingTiles";
import { headingClass, mutedClass } from "@/components/ui";
import { api } from "@/lib/api";
import type { Briefing } from "@/lib/types";

// Home: a form for a new briefing, then a tile per briefing. api() sends signed-out
// users to /login.
export default function HomePage() {
  const [briefings, setBriefings] = useState<Briefing[] | null>(null);

  const load = useCallback(async () => {
    setBriefings(await api<Briefing[]>("/briefings"));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  if (briefings === null) return <p className={mutedClass}>Loading…</p>;

  return (
    <>
      <h2 className="mb-3 font-semibold">New briefing</h2>
      <BriefingForm onCreated={load} />

      <h2 className={headingClass}>Your briefings</h2>
      <BriefingTiles briefings={briefings} />
    </>
  );
}
