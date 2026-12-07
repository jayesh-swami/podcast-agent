"use client";

import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

import { LinkButton, mutedClass } from "@/components/ui";
import { api } from "@/lib/api";
import type { User } from "@/lib/types";

// The signed-in account and a sign-out link, in the header of every page but /login.
export default function UserMenu() {
  const pathname = usePathname();
  const onLogin = pathname === "/login";
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    // Again after each navigation, so the header follows a sign-in or sign-out
    if (!onLogin) api<User>("/auth/me").then(setUser);
  }, [onLogin]);

  if (onLogin) return null;

  async function signOut() {
    await api("/auth/logout", { method: "POST" });
    window.location.href = "/login";
  }

  return (
    <div className="flex min-w-0 items-center gap-3">
      {user && <span className={`truncate ${mutedClass}`}>{user.email}</span>}
      <LinkButton onClick={signOut} className="shrink-0">Sign out</LinkButton>
    </div>
  );
}
