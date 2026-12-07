"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import Bars from "@/components/Bars";
import Icon from "@/components/Icon";
import { Button, ErrorText, Input, LinkButton, cardClass, mutedClass, staggered } from "@/components/ui";
import { ApiError, post } from "@/lib/api";
import type { User } from "@/lib/types";

const STEPS = [
  "Pick a topic and a time",
  "An agent researches it",
  "Get your episode every day",
];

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
    // Side by side on a computer; on a phone, the form below
    <div className="mx-auto grid max-w-sm grid-cols-1 gap-8 sm:mt-12 sm:max-w-none sm:grid-cols-2 sm:items-center">
      <div>
        <Bars moving className="mb-6 h-12 text-orange-600 dark:text-orange-500" />
        <h1 className="text-4xl font-bold tracking-tight text-balance">
          Your topic, as a <span className="text-orange-600 dark:text-orange-500">daily podcast</span>
        </h1>
        <ul className="mt-6 space-y-3">
          {STEPS.map((step, i) => (
            <li key={step} className="flex items-center gap-3 motion-safe:animate-rise" style={staggered(i)}>
              <span className="rounded-lg bg-zinc-200/70 p-1.5 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-300">
                <Icon name="check" className="size-4" />
              </span>
              {step}
            </li>
          ))}
        </ul>
      </div>

      <div className={`shadow-sm ${cardClass}`}>
        <h2 className="text-lg font-semibold">{signingUp ? "Create account" : "Sign in"}</h2>
        <form onSubmit={submit} className="mt-4 flex flex-col gap-3">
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
    </div>
  );
}
