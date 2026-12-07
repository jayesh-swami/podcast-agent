import type { ButtonHTMLAttributes } from "react";

const BUTTON_COLORS = {
  orange: "bg-orange-600 text-white hover:bg-orange-700",
  red: "bg-red-600 text-white hover:bg-red-700",
  grey: "bg-zinc-100 hover:bg-zinc-200 dark:bg-zinc-800 dark:hover:bg-zinc-700",
};

export default function Button({
  className = "",
  color = "orange",
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { color?: keyof typeof BUTTON_COLORS }) {
  return (
    <button
      className={`cursor-pointer rounded-xl px-5 py-2.5 font-semibold transition disabled:opacity-60 motion-safe:active:scale-95 ${BUTTON_COLORS[color]} ${className}`}
      {...props}
    />
  );
}
