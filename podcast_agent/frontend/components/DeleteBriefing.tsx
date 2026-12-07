"use client";

import { useRef, useState } from "react";

import Icon from "@/components/Icon";
import { Button, ErrorText, mutedClass } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import type { Briefing } from "@/lib/types";

// A trash button that asks before it deletes. The dialog is the browser's own <dialog>:
// it handles Escape and keeps the focus inside.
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
      setError(err instanceof ApiError ? err.message : "Something went wrong");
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

      <dialog
        ref={dialog}
        className="m-auto w-[calc(100%-2rem)] max-w-sm rounded-2xl bg-white p-6 text-zinc-900 shadow-xl transition backdrop:bg-black/50 backdrop:backdrop-blur-sm motion-safe:starting:open:scale-95 motion-safe:starting:open:opacity-0 dark:bg-zinc-900 dark:text-zinc-100"
      >
        <h2 className="text-lg font-semibold">Delete this briefing?</h2>
        <p className={`mt-2 wrap-break-word ${mutedClass}`}>
          “{briefing.topic}” and all its episodes will be deleted.
        </p>
        {error && <ErrorText>{error}</ErrorText>}
        <div className="mt-6 flex justify-end gap-3">
          <Button type="button" color="grey" onClick={() => dialog.current?.close()}>
            Cancel
          </Button>
          <Button type="button" color="red" onClick={remove} disabled={busy}>
            Delete
          </Button>
        </div>
      </dialog>
    </>
  );
}
