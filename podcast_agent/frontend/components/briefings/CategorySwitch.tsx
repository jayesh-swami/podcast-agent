import { labelClass } from "@/components/ui/Field";
import { CATEGORIES } from "@/lib/categories";
import type { Category } from "@/lib/types";

// Radio buttons drawn as one switch: the checked one is filled.
export default function CategorySwitch({
  value,
  onChange,
}: {
  value: Category;
  onChange: (category: Category) => void;
}) {
  return (
    <fieldset>
      <legend className={labelClass}>Category</legend>
      <div className="flex gap-1 rounded-xl border border-zinc-300 p-1 dark:border-zinc-700">
        {Object.entries(CATEGORIES).map(([option, { label }]) => (
          <label
            key={option}
            className="cursor-pointer rounded-lg px-3 py-2 text-sm font-medium transition has-checked:bg-zinc-900 has-checked:text-white dark:has-checked:bg-zinc-100 dark:has-checked:text-zinc-900 has-focus-visible:ring-3 has-focus-visible:ring-orange-500/40"
          >
            <input
              type="radio"
              name="category"
              className="sr-only"
              checked={value === option}
              onChange={() => onChange(option as Category)}
            />
            {label}
          </label>
        ))}
      </div>
    </fieldset>
  );
}
