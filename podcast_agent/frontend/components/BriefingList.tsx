"use client";

import { LinkButton, listClass, mutedClass, rowClass } from "@/components/ui";
import { api } from "@/lib/api";
import type { Briefing } from "@/lib/types";

export default function BriefingList({
  briefings,
  onDeleted,
}: {
  briefings: Briefing[];
  onDeleted: () => void;
}) {
  if (briefings.length === 0) {
    return <p className={mutedClass}>No briefings yet. Add a topic above.</p>;
  }

  async function remove(b: Briefing) {
    if (!confirm(`Delete "${b.topic}" and all its episodes?`)) return;
    await api(`/briefings/${b.id}`, { method: "DELETE" });
    onDeleted();
  }

  return (
    <ul className={listClass}>
      {briefings.map((b) => (
        <li key={b.id} className={rowClass}>
          <div>
            <div>{b.topic}</div>
            <div className={mutedClass}>
              <span className="capitalize">{b.category}</span> · daily at{" "}
              {b.daily_time.slice(0, 5)} ({b.timezone}) · next{" "}
              {new Date(b.next_run_at).toLocaleString(undefined, {
                weekday: "short",
                hour: "2-digit",
                minute: "2-digit",
              })}
            </div>
          </div>
          <LinkButton onClick={() => remove(b)}>Delete</LinkButton>
        </li>
      ))}
    </ul>
  );
}
