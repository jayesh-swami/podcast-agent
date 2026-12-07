import type { IconName } from "@/components/ui/Icon";
import type { Category } from "@/lib/types";

// How each category looks: its name, and the icon and color of its square.
export const CATEGORIES: Record<Category, { label: string; icon: IconName; color: string }> = {
  general: {
    label: "General",
    icon: "globe",
    color: "bg-sky-100 text-sky-700 dark:bg-sky-500/15 dark:text-sky-300",
  },
  news: {
    label: "News",
    icon: "news",
    color: "bg-violet-100 text-violet-700 dark:bg-violet-500/15 dark:text-violet-300",
  },
  finance: {
    label: "Finance",
    icon: "chart",
    color: "bg-emerald-100 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300",
  },
};
