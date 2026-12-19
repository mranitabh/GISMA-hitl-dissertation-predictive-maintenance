"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";

export function Logo() {
  return (
    <Link href="/brands" className="flex items-center gap-2.5 text-2xl font-extrabold text-white no-underline">
      <svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true">
        <path d="M2 17C7 8 12 5 17 5s10 3 15 12c-5 9-10 12-15 12S7 26 2 17z" fill="#fff" />
        <circle cx="17" cy="17" r="7" fill="#f2a100" />
        <circle cx="17" cy="17" r="3" fill="#141414" />
      </svg>
      <span>
        Drishti <small className="text-sm font-medium opacity-85">brand intelligence OS</small>
      </span>
    </Link>
  );
}

export function TopBar({ children }: { children?: React.ReactNode }) {
  async function logout() {
    await api("/auth/logout", { method: "POST" }).catch(() => {});
    location.href = "/login";
  }
  return (
    <header className="bg-band text-white">
      <div className="wrap flex flex-wrap items-center gap-x-5 gap-y-3 py-3">
        <Logo />
        <div className="flex flex-1 flex-wrap items-center justify-end gap-3">
          {children}
          <button onClick={logout} className="min-h-11 rounded-lg px-3 font-medium text-white hover:bg-white/15">
            Sign out
          </button>
        </div>
      </div>
    </header>
  );
}

/** Horizontal bars: rows of [label, value, variant?]. Variant "" = you, "g" = rival/support, "k" = ink. */
export function Bars({ rows, fmt }: { rows: [string, number, ("" | "g" | "k")?][]; fmt: (v: number) => string }) {
  const max = Math.max(...rows.map((r) => r[1]), 1);
  return (
    <div>
      {rows.map(([label, v, cls], i) => (
        <div className="bar" key={`${label}-${i}`}>
          <span>{label}</span>
          <div className="t">
            <div className={`f ${cls ?? ""}`} style={{ width: `${((v / max) * 100).toFixed(1)}%` }} />
          </div>
          <b>{fmt(v)}</b>
        </div>
      ))}
    </div>
  );
}

export function Spark({ values }: { values: number[] }) {
  const w = 110, h = 28, mx = Math.max(...values), mn = Math.min(...values);
  const pts = values
    .map((v, i) => `${((i / (values.length - 1)) * w).toFixed(1)},${(2 + ((v - mn) / (mx - mn || 1)) * (h - 4)).toFixed(1)}`)
    .join(" ");
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} aria-hidden="true">
      <polyline points={pts} fill="none" stroke="currentColor" strokeWidth="2" />
    </svg>
  );
}

/** Tracks an element's width so SVG charts draw at their real size. */
export function useWidth<T extends Element>(fallback = 600) {
  const ref = useRef<T>(null);
  const [w, setW] = useState(fallback);
  useEffect(() => {
    if (!ref.current) return;
    const ro = new ResizeObserver(([e]) => setW(Math.max(260, Math.round(e.contentRect.width))));
    ro.observe(ref.current);
    return () => ro.disconnect();
  }, []);
  return [ref, w] as const;
}
