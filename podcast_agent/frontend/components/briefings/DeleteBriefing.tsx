"use client";

import { useRef, useState } from "react";

import ConfirmDialog from "@/components/ui/ConfirmDialog";
import Icon from "@/components/ui/Icon";
import { api, errorMessage } from "@/lib/api";
import type { Briefing } from "@/lib/types";

// A trash button that asks before it deletes.
export default function DeleteBriefing({
  briefing,
  onDeleted,
}: {
  briefing: Briefing;
  onDeleted: () => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function remove() {
    setBusy(true);
    setError("");
    try {
      await api(`/briefings/${briefing.id}`, { method: "DELETE" });
      dialog.current?.close();
      onDeleted();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <button
        type="button"
        onClick={() => dialog.current?.showModal()}
        aria-label={`Delete "${briefing.topic}"`}
        title="Delete"
        // relative z-1: on the home page, above the link that covers the whole card
        className="relative z-1 shrink-0 cursor-pointer rounded-xl p-2 text-zinc-500 transition hover:bg-red-100 hover:text-red-700 motion-safe:active:scale-90 dark:text-zinc-400 dark:hover:bg-red-500/15 dark:hover:text-red-300"
      >
        <Icon name="trash" />
      </button>

      <ConfirmDialog
        dialog={dialog}
        title="Delete this briefing?"
        action="Delete"
        error={error}
        busy={busy}
        onConfirm={remove}
      >
        “{briefing.topic}” and all its episodes will be deleted.
      </ConfirmDialog>
    </>
  );
}
