"use client";

import { usePathname } from "next/navigation";

import { LinkButton } from "@/components/ui";
import { api } from "@/lib/api";

export default function SignOut() {
  const pathname = usePathname();
  if (pathname === "/login") return null;

  async function signOut() {
    await api("/auth/logout", { method: "POST" });
    window.location.href = "/login";
  }

  return <LinkButton onClick={signOut}>Sign out</LinkButton>;
}
