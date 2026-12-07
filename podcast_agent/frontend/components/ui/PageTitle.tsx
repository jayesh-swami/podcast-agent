import type { ReactNode } from "react";

import { mutedClass } from "@/components/ui/styles";

// The top of a page: a big title and a grey line under it.
export default function PageTitle({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="mb-6">
      <h1 className="text-3xl font-bold tracking-tight text-balance">{title}</h1>
      <p className={`mt-1 ${mutedClass}`}>{children}</p>
    </div>
  );
}
