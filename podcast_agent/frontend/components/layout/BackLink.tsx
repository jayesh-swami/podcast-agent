import Link from "next/link";

import Icon from "@/components/ui/Icon";
import { mutedClass } from "@/components/ui/styles";

export default function BackLink({ href, children }: { href: string; children: string }) {
  return (
    <Link href={href} className={`mb-4 inline-flex items-center gap-1 hover:underline ${mutedClass}`}>
      <Icon name="arrowLeft" className="size-4" /> {children}
    </Link>
  );
}
