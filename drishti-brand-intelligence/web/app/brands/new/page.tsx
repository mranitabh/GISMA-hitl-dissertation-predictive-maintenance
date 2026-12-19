"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { TopBar } from "@/components/ui";
import { api, post } from "@/lib/api";
import { inr } from "@/lib/format";
import type { Brand, Candidate, Category, Competitor, Entity } from "@/lib/types";

const ENTITY_LABEL: Record<string, string> = {
  website: "Website", instagram: "Instagram", marketplace_search: "Marketplace search", google_search: "Google search",
};

export default function NewBrand() {
  const router = useRouter();
  const [cats, setCats] = useState<Category[]>([]);
  const [name, setName] = useState("");
  const [category, setCategory] = useState("");
  const [cand, setCand] = useState<Candidate | null>(null);
  const [keepEntity, setKeepEntity] = useState<boolean[]>([]);
  const [rivals, setRivals] = useState<Competitor[]>([]);
  const [newRival, setNewRival] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  useEffect(() => { api<Category[]>("/v1/categories").then(setCats).catch(() => {}); }, []);

  async function find(e: React.FormEvent) {
    e.preventDefault(); setBusy(true); setErr("");
    try {
      const c = await post<Candidate>("/v1/brands/resolve", { name, category: category || null });
      setCand(c);
      setCategory(c.category ?? "");
      setKeepEntity(c.entities.map((x) => x.verified));
      setRivals(c.competitors);
    } catch (x) { setErr((x as Error).message); } finally { setBusy(false); }
  }

  async function changeCategory(key: string) {
    setCategory(key);
    if (!cand || !key) return;
    const c = await post<Candidate>("/v1/brands/resolve", { name: cand.name, category: key });
    setCand(c); setRivals(c.competitors);
  }

  function addRival(e: React.FormEvent) {
    e.preventDefault();
    const n = newRival.trim();
    if (!n || rivals.some((r) => r.name.toLowerCase() === n.toLowerCase())) return;
    setRivals([...rivals, { name: n, typical_price: null, strength: 0.5, reasons: ["Added by you"], source: "user" }]);
    setNewRival("");
  }

  async function confirm() {
    if (!cand || !category) return;
    setBusy(true); setErr("");
    try {
      const entities: Entity[] = cand.entities.filter((_, i) => keepEntity[i]).map(({ note: _n, ...e }) => e);
      const b = await post<Brand>("/v1/brands", {
        name: cand.name, category, price_low: cand.price_low, price_high: cand.price_high, entities, competitors: rivals,
      });
      router.push(`/brands/${b.id}`);
    } catch (x) { setErr((x as Error).message); setBusy(false); }
  }

  return (
    <>
      <TopBar />
      <main className="wrap py-10">
        <h1>Track a brand</h1>
        <p className="lede">Type any company or product. Drishti builds its brand graph, and you confirm it.</p>
        <form onSubmit={find} className="flex flex-wrap gap-2">
          <input id="brand-name" aria-label="Company or product" required className="field flex-[1_1_280px]"
            placeholder="e.g. Kesar saffron face serum" value={name} onChange={(e) => setName(e.target.value)} />
          <select id="brand-category" aria-label="Category" className="field" value={category}
            onChange={(e) => setCategory(e.target.value)}>
            <option value="">Detect category</option>
            {cats.map((c) => <option key={c.key} value={c.key}>{c.label}</option>)}
          </select>
          <button className="btn primary" disabled={busy}>{busy && !cand ? "Finding…" : "Find brand"}</button>
        </form>
        {err && <p className="error mt-3" role="alert">{err}</p>}

        {cand && (
          <div className="mt-10 grid gap-8 lg:grid-cols-2">
            <div>
              <h2>{cand.name}</h2>
              <div className="card mt-4">
                <h3>Category</h3>
                {cand.category ? (
                  <p className="note">Detected with {Math.round(cand.category_confidence * 100)}% confidence. Change it if wrong.</p>
                ) : (
                  <p className="error">We could not tell the category from the name. Pick one to find competitors.</p>
                )}
                <select aria-label="Confirm category" className="field mt-2 w-full" value={category}
                  onChange={(e) => changeCategory(e.target.value)}>
                  <option value="">Choose a category</option>
                  {cats.map((c) => <option key={c.key} value={c.key}>{c.label}</option>)}
                </select>
                {cand.price_low != null && (
                  <p className="note mt-2">Typical price band {inr(cand.price_low)} to {inr(cand.price_high ?? 0)}</p>
                )}
              </div>
              <div className="card mt-4">
                <h3>Where we will track it</h3>
                <p className="note">Unticked items are guesses we have not checked. Tick only what is really yours.</p>
                <ul className="mt-2">
                  {cand.entities.map((e, i) => (
                    <li key={`${e.type}${e.ref}`} className="flex items-start gap-3 border-b border-line py-2">
                      <input type="checkbox" className="mt-1.5 size-5" id={`ent-${i}`} checked={keepEntity[i] ?? false}
                        onChange={(x) => setKeepEntity(keepEntity.map((k, j) => (j === i ? x.target.checked : k)))} />
                      <label htmlFor={`ent-${i}`} className="min-w-0">
                        <b>{ENTITY_LABEL[e.type] ?? e.type}</b> <span className="break-all">{e.ref}</span>
                        {e.note && <span className="note block">{e.note}</span>}
                      </label>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
            <div>
              <h2>Competitors</h2>
              <p className="lede">Closest rivals by category, price band and product terms. Remove or add your own.</p>
              <ul>
                {rivals.map((r) => (
                  <li key={r.name} className="flex items-center gap-3 border-b border-line py-3">
                    <div className="flex-1">
                      <b>{r.name}</b>
                      {r.typical_price != null && <span className="note"> · {inr(r.typical_price)}</span>}
                      <span className="note block">{r.reasons.join(" · ")}</span>
                    </div>
                    <span className="font-bold tabular-nums">{Math.round(r.strength * 100)}</span>
                    <button type="button" className="btn" aria-label={`Remove ${r.name}`}
                      onClick={() => setRivals(rivals.filter((x) => x !== r))}>Remove</button>
                  </li>
                ))}
              </ul>
              <form onSubmit={addRival} className="mt-3 flex gap-2">
                <input id="new-rival" aria-label="Add a competitor" className="field flex-1" placeholder="Add a competitor"
                  value={newRival} onChange={(e) => setNewRival(e.target.value)} maxLength={200} />
                <button className="btn">Add</button>
              </form>
              <button className="btn primary mt-8 w-full" onClick={confirm} disabled={busy || !category}>
                {busy ? "Saving…" : `Confirm and open the command centre`}
              </button>
              <p className="note mt-2">{cand.provenance.note}</p>
            </div>
          </div>
        )}
      </main>
    </>
  );
}
