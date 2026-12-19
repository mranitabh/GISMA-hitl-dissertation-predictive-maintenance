"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { api, post } from "@/lib/api";

type AuthConfig = { email_code: boolean; google: boolean; dev_echo_otp: boolean };

function Login() {
  const next = useSearchParams().get("next");
  const dest = next && next.startsWith("/") && !next.startsWith("//") ? next : "/brands";
  const [cfg, setCfg] = useState<AuthConfig | null>(null);
  const [email, setEmail] = useState("");
  const [code, setCode] = useState("");
  const [step, setStep] = useState<"email" | "code">("email");
  const [devCode, setDevCode] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  useEffect(() => { api<AuthConfig>("/auth/config").then(setCfg).catch(() => {}); }, []);

  async function sendCode(e: React.FormEvent) {
    e.preventDefault(); setBusy(true); setErr("");
    try {
      const r = await post<{ dev_code?: string }>("/auth/code", { email });
      setDevCode(r.dev_code ?? null); setStep("code");
    } catch (x) { setErr((x as Error).message); } finally { setBusy(false); }
  }
  async function verify(e: React.FormEvent) {
    e.preventDefault(); setBusy(true); setErr("");
    try { await post("/auth/verify", { email, code }); location.href = dest; }
    catch (x) { setErr((x as Error).message); setBusy(false); }
  }

  return (
    <main className="grid min-h-screen md:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]">
      <div className="flex flex-col justify-between gap-10 bg-band p-8 text-white md:p-14">
        <div className="flex items-center gap-2.5 text-2xl font-extrabold">
          <svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true">
            <path d="M2 17C7 8 12 5 17 5s10 3 15 12c-5 9-10 12-15 12S7 26 2 17z" fill="#fff" />
            <circle cx="17" cy="17" r="7" fill="#f2a100" /><circle cx="17" cy="17" r="3" fill="#141414" />
          </svg>
          Drishti
        </div>
        <div>
          <h1>See your brand the way India sees it.</h1>
          <p className="mt-4 max-w-[46ch] text-lg opacity-90">
            Live sales and traffic, your rank on every marketplace and quick-commerce shelf, what competitors just did,
            and where the next rupee should go.
          </p>
        </div>
        <p className="text-sm opacity-80">दृष्टि · vision</p>
      </div>
      <div className="flex items-center justify-center p-8">
        <div className="w-full max-w-sm">
          <h2>Sign in</h2>
          <p className="lede">We email you a 6-digit code. No password needed.</p>
          {step === "email" ? (
            <form onSubmit={sendCode} className="grid gap-3">
              <label htmlFor="email" className="font-medium">Work email</label>
              <input id="email" type="email" required autoComplete="email" className="field"
                value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@company.in" />
              <button className="btn primary" disabled={busy}>{busy ? "Sending…" : "Email me a code"}</button>
            </form>
          ) : (
            <form onSubmit={verify} className="grid gap-3">
              <label htmlFor="code" className="font-medium">Code sent to {email}</label>
              <input id="code" inputMode="numeric" autoComplete="one-time-code" pattern="\d{6}" maxLength={6} required
                className="field text-2xl tracking-[.3em]" value={code} onChange={(e) => setCode(e.target.value.replace(/\D/g, ""))} />
              {devCode && <p className="note">Development mode, no email server: your code is <b>{devCode}</b></p>}
              <button className="btn primary" disabled={busy || code.length !== 6}>{busy ? "Checking…" : "Sign in"}</button>
              <button type="button" className="text-start text-sm underline" onClick={() => { setStep("email"); setCode(""); }}>
                Use a different email
              </button>
            </form>
          )}
          {err && <p className="error mt-3" role="alert">{err}</p>}
          {cfg?.google && (
            <>
              <p className="note my-4 text-center">or</p>
              <a href="/api/auth/google/start" className="btn flex items-center justify-center no-underline">Continue with Google</a>
            </>
          )}
        </div>
      </div>
    </main>
  );
}

export default function LoginPage() {
  return <Suspense><Login /></Suspense>;
}
