import type { ButtonHTMLAttributes } from "react";

import { mutedClass } from "@/components/ui/styles";

export default function LinkButton({ className = "", ...props }: ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      type="button"
      className={`cursor-pointer text-sm underline transition hover:text-orange-600 dark:hover:text-orange-400 ${mutedClass} ${className}`}
      {...props}
    />
  );
}
