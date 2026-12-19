"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { TopBar } from "@/components/ui";
import { api } from "@/lib/api";
import type { Brand } from "@/lib/types";

export default function BrandsPage() {
  const [brands, setBrands] = useState<Brand[] | null>(null);
  const [me, setMe] = useState<{ email: string; tenant: { name: string } } | null>(null);
  useEffect(() => {
    api<Brand[]>("/v1/brands").then(setBrands).catch(() => setBrands([]));
    api<typeof me>("/auth/me").then(setMe).catch(() => {});
  }, []);

  return (
    <>
      <TopBar />
      <main className="wrap py-10">
        <p className="note">{me ? `${me.tenant.name} · ${me.email}` : "\u00a0"}</p>
        <div className="mt-1 flex flex-wrap items-end justify-between gap-4">
          <h1>Your brands</h1>
          <Link href="/brands/new" className="btn primary flex items-center no-underline">Track a brand</Link>
        </div>
        {brands === null ? (
          <p className="lede">Loading…</p>
        ) : brands.length === 0 ? (
          <div className="card mt-8 max-w-xl">
            <h3>Start with one name</h3>
            <p className="lede">Type a company or product. Drishti finds its category, likely website and handles, and its closest
              competitors, then opens the command centre.</p>
            <Link href="/brands/new" className="btn primary inline-flex items-center no-underline">Track your first brand</Link>
          </div>
        ) : (
          <ul className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {brands.map((b) => (
              <li key={b.id}>
                <Link href={`/brands/${b.id}`} className="card block h-full no-underline hover:border-ink">
                  <h3>{b.name}</h3>
                  <p className="note mt-1">{b.category_label} · {b.competitors.length} competitors tracked</p>
                  <p className="mt-3 text-sm">{b.competitors.slice(0, 3).map((c) => c.name).join(", ")}</p>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </main>
    </>
  );
}
