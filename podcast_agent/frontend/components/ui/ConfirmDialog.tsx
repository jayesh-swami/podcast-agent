import type { ReactNode, RefObject } from "react";

import Button from "@/components/ui/Button";
import ErrorText from "@/components/ui/ErrorText";
import { mutedClass } from "@/components/ui/styles";

// "Are you sure?", on the browser's own <dialog>: it handles Escape and keeps the focus
// inside. The caller opens and closes it through the ref.
export default function ConfirmDialog({
  dialog,
  title,
  children,
  action,
  error,
  busy,
  onConfirm,
}: {
  dialog: RefObject<HTMLDialogElement | null>;
  title: string;
  children: ReactNode;
  action: string; // the red button's text
  error: string;
  busy: boolean;
  onConfirm: () => void;
}) {
  return (
    <dialog
      ref={dialog}
      className="m-auto w-[calc(100%-2rem)] max-w-sm rounded-2xl bg-white p-6 text-zinc-900 shadow-xl transition backdrop:bg-black/50 backdrop:backdrop-blur-sm motion-safe:starting:open:scale-95 motion-safe:starting:open:opacity-0 dark:bg-zinc-900 dark:text-zinc-100"
    >
      <h2 className="text-lg font-semibold">{title}</h2>
      <p className={`mt-2 wrap-break-word ${mutedClass}`}>{children}</p>
      {error && <ErrorText>{error}</ErrorText>}
      <div className="mt-6 flex justify-end gap-3">
        <Button type="button" color="grey" onClick={() => dialog.current?.close()}>
          Cancel
        </Button>
        <Button type="button" color="red" onClick={onConfirm} disabled={busy}>
          {action}
        </Button>
      </div>
    </dialog>
  );
}
