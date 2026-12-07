"use client";

import Icon from "@/components/ui/Icon";

// Switches the "dark" class on <html> and remembers the choice. The script in layout.tsx
// reads it on the next visit. No state: the class decides which icon is shown.
export default function ThemeToggle() {
  function toggle() {
    const dark = document.documentElement.classList.toggle("dark");
    localStorage.setItem("theme", dark ? "dark" : "light");
  }

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label="Switch between light and dark"
      className="rounded-xl border border-zinc-200 bg-white p-2 transition hover:border-orange-500 motion-safe:hover:rotate-12 motion-safe:active:scale-90 dark:border-zinc-800 dark:bg-zinc-900"
    >
      <Icon name="moon" className="size-5 dark:hidden" />
      <Icon name="sun" className="hidden size-5 dark:block" />
    </button>
  );
}
