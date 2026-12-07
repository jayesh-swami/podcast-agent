"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import Button from "@/components/ui/Button";
import ErrorText from "@/components/ui/ErrorText";
import Field from "@/components/ui/Field";
import Input from "@/components/ui/Input";
import LinkButton from "@/components/ui/LinkButton";
import { cardClass, mutedClass } from "@/components/ui/styles";
import { errorMessage, post } from "@/lib/api";
import { pageAfterSignIn } from "@/lib/signIn";
import type { User } from "@/lib/types";

// Signs in, or creates an account: the same two fields.
export default function SignInForm() {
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
      router.push(pageAfterSignIn());
    } catch (err) {
      setError(errorMessage(err));
      setBusy(false);
    }
  }

  const signingUp = mode === "signup";
  return (
    <div className={`shadow-sm ${cardClass}`}>
      <h2 className="text-lg font-semibold">{signingUp ? "Create account" : "Sign in"}</h2>
      <form onSubmit={submit} className="mt-4 flex flex-col gap-3">
        <Field label="Email">
          <Input
            type="email"
            autoComplete="email"
            className="w-full"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </Field>
        <Field label={signingUp ? "Password (8 or more characters)" : "Password"}>
          <Input
            type="password"
            autoComplete={signingUp ? "new-password" : "current-password"}
            className="w-full"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            minLength={8}
            required
          />
        </Field>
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
