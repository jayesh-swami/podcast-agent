"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { Button, ErrorText, Input, LinkButton, mutedClass } from "@/components/ui";
import { ApiError, post } from "@/lib/api";
import type { User } from "@/lib/types";

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState<"login" | "signup">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      // The API sets the session cookie; the browser keeps it for later calls.
      await post<User>(`/auth/${mode}`, { email, password });
      router.push("/");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong");
      setBusy(false);
    }
  }

  const signingUp = mode === "signup";
  return (
    <div className="mx-auto mt-12 max-w-sm">
      <h1 className="text-2xl font-semibold">{signingUp ? "Create account" : "Sign in"}</h1>
      <p className={`mt-1 ${mutedClass}`}>
        Pick a topic and a time. Get a five-minute podcast on it every day.
      </p>
      <form onSubmit={submit} className="mt-6 flex flex-col gap-3">
        <Input
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        <Input
          type="password"
          placeholder={signingUp ? "Password (8+ characters)" : "Password"}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          minLength={8}
          required
        />
        <Button disabled={busy}>{signingUp ? "Create account" : "Sign in"}</Button>
      </form>
      {error && <ErrorText>{error}</ErrorText>}
      <p className={`mt-4 ${mutedClass}`}>
        {signingUp ? "Already have an account? " : "New here? "}
        <LinkButton onClick={() => setMode(signingUp ? "login" : "signup")}>
          {signingUp ? "Sign in" : "Create an account"}
        </LinkButton>
      </p>
    </div>
  );
}
