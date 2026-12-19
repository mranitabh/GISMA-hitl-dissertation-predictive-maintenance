"use client";

import { use, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { Bars, Spark, TopBar, useWidth } from "@/components/ui";
import { api } from "@/lib/api";
import { clock, inr, inrShort, num, ordinal, waited } from "@/lib/format";
import type { LiveEvent, Rival, Snapshot } from "@/lib/types";

const SECTIONS = [
  ["pulse", "Live pulse"], ["rank", "Rankings"], ["rivals", "Competitors"],
  ["market", "Potential market"], ["leads", "Leads & surveys"], ["actions", "Next best actions"],
] as const;

export default function Dashboard({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [s, setS] = useState<Snapshot | null>(null);
  const [err, setErr] = useState("");
  const [events, setEvents] = useState<LiveEvent[]>([]);
  const [extra, setExtra] = useState({ orders: 0, leads: 0, revenue: 0 });
  const [connected, setConnected] = useState(false);
  const [now, setNow] = useState("");

  useEffect(() => {
    let alive = true;
    const load = () =>
      api<Snapshot>(`/v1/brands/${id}/snapshot`)
        .then((x) => { if (alive) { setS(x); setExtra({ orders: 0, leads: 0, revenue: 0 }); } })
        .catch((e) => alive && setErr(e.message));
    load();
    const t = setInterval(load, 60_000);
    const c = setInterval(() => setNow(clock()), 1000);
    return () => { alive = false; clearInterval(t); clearInterval(c); };
  }, [id]);

  useEffect(() => {
    const es = new EventSource(`/api/v1/brands/${id}/live`);
    es.onopen = () => setConnected(true);
    es.onerror = () => setConnected(false);
    es.addEventListener("activity", (m) => {
      const ev = JSON.parse((m as MessageEvent).data) as LiveEvent;
      setEvents((xs) => [ev, ...xs].slice(0, 12));
      if (ev.kind === "order") setExtra((x) => ({ ...x, orders: x.orders + 1, revenue: x.revenue + ev.amount_inr }));
      if (ev.kind === "lead") setExtra((x) => ({ ...x, leads: x.leads + 1 }));
    });
    return () => es.close();
  }, [id]);

  if (err) return (<><TopBar /><main className="wrap py-10"><h1>Brand not found</h1>
    <p className="lede">{err}</p><Link href="/brands" className="underline">Back to your brands</Link></main></>);
  if (!s) return (<><TopBar /><main className="wrap py-10"><p className="lede">Reading the market…</p></main></>);

  const p = s.pulse;
  const avgRank = Math.max(1, Math.round(s.rankings.channels.reduce((a, r) => a + r.rank, 0) / s.rankings.channels.length));
  const top = s.market.cities[0];
  const orders = p.orders_today + extra.orders;

  return (
    <>
      <TopBar>
        <span className="flex items-center gap-2 text-sm font-bold" aria-live="off">
          <span className="dot" />{connected ? "Live" : "Connecting"}{now && ` · ${now}`}
        </span>
      </TopBar>
      <nav className="border-b border-line bg-bg min-[900px]:sticky min-[900px]:top-0 min-[900px]:z-10">
        <div className="wrap scroll flex gap-1 py-1.5">
          <Link href="/brands" className="whitespace-nowrap rounded-lg px-3 py-2.5 font-medium text-mute no-underline hover:bg-zone">All brands</Link>
          {SECTIONS.map(([k, l]) => (
            <a key={k} href={`#${k}`} className="whitespace-nowrap rounded-lg px-3 py-2.5 font-medium text-ink no-underline hover:bg-zone">{l}</a>
          ))}
        </div>
      </nav>

      <main>
        <section id="pulse" className="band">
          <div className="wrap">
            {s.provenance.mode === "simulated" && (
              <p className="mb-5 rounded-lg bg-zone px-4 py-2.5 text-sm">
                <b>Sample data.</b> {s.provenance.note} Your brand and competitors are real; the numbers are simulated.
              </p>
            )}
            <div className="grid items-start gap-7 lg:grid-cols-[minmax(0,1.35fr)_minmax(0,1fr)]">
              <div>
                <h1>{s.brand.name} ranks {ordinal(avgRank)} in {s.brand.category_label}, and {top.city} wants more than you sell there</h1>
                <p className="lede">{s.brand.category_label} · {s.competitors.length - 1} rivals tracked across {s.rankings.channels.length} channels and {s.market.cities.length} cities.</p>
                <div className="kpis">
                  <Kpi v={num(p.on_site_now)} l="on site right now" />
                  <Kpi v={num(p.clicks_today)} l="clicks today" />
                  <Kpi v={num(orders)} l={`${p.order_label.toLowerCase()} today`} />
                  <Kpi v={`${((orders / Math.max(p.clicks_today, 1)) * 100).toFixed(2)}%`} l="click to order" />
                  <Kpi v={inrShort(p.revenue_today_inr + extra.revenue)} l="revenue today" />
                  <Kpi v={num(p.leads_today + extra.leads)} l="leads today" />
                </div>
                <div className="card">
                  <h3>Visitors per minute, last 60 minutes</h3>
                  <Traffic values={p.visitors_per_minute} />
                </div>
              </div>
              <div className="card">
                <h3>Happening right now</h3>
                <p className="note">Orders, leads and competitor moves as they land</p>
                <ul className="feed" aria-live="polite">
                  {events.length === 0 && <li className="note">Waiting for the first event…</li>}
                  {events.map((e) => <FeedItem key={e.seq} e={e} orderLabel={p.order_label.replace(/s$/, "")} />)}
                </ul>
              </div>
            </div>
            <div className="mt-7 grid gap-6 lg:grid-cols-2">
              <div><h3>Today&apos;s funnel</h3><Bars rows={p.funnel.map((f) => [f.stage, f.value])} fmt={num} /></div>
              <div>
                <h3>How India pays you today</h3>
                <Bars rows={Object.entries(p.payment_mix_pct)} fmt={(v) => `${Math.round(v)}%`} />
                <h3 className="mt-4">Where clicks come from</h3>
                <Bars rows={Object.entries(p.traffic_sources_pct).map(([k, v]) => [k, v, "g"])} fmt={(v) => `${Math.round(v)}%`} />
              </div>
            </div>
          </div>
        </section>

        <section id="rank" className="band alt">
          <div className="wrap">
            <h2>Where you rank, channel by channel</h2>
            <p className="lede">One Brand Rank Index blends search, marketplace and quick-commerce shelf position.</p>
            <div className="mb-5 flex flex-wrap items-end gap-7">
              <b className="text-[clamp(56px,8vw,92px)] font-extrabold leading-[.9] text-brand">{s.rankings.brand_rank_index}</b>
              <div className="max-w-[40ch]">
                <h3>Brand Rank Index for {s.brand.name}</h3>
                <p className="note">Out of 100. Built from your average shelf position and customer sentiment.</p>
              </div>
            </div>
            <div className="scroll">
              <table className="stack">
                <thead><tr><th>Channel</th><th>Your rank</th><th>24h change</th><th>Last 14 days</th><th>Share of shelf</th><th>Rank #1 is</th></tr></thead>
                <tbody>
                  {s.rankings.channels.map((r) => (
                    <tr key={r.channel}>
                      <td data-l="Channel">{r.channel}</td>
                      <td data-l="Your rank"><b>#{r.rank}</b></td>
                      <td data-l="24h change" className={r.change_24h > 0 ? "up" : r.change_24h < 0 ? "dn" : ""}>
                        {r.change_24h > 0 ? `▲ ${r.change_24h}` : r.change_24h < 0 ? `▼ ${-r.change_24h}` : "no change"}
                      </td>
                      <td data-l="Last 14 days"><Spark values={r.history_14d.map((x) => -x)} /></td>
                      <td data-l="Share of shelf">{r.share_of_shelf}%</td>
                      <td data-l="Rank #1 is">{r.leader}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>

        <section id="rivals" className="band">
          <div className="wrap">
            <h2>{s.brand.name} against {s.competitors.length - 1} competitors</h2>
            <p className="lede">Price against what customers feel. Bubble size is share of voice.</p>
            <div className="grid gap-6 lg:grid-cols-2">
              <div className="card"><PositionMap brands={s.competitors} /></div>
              <div className="scroll">
                <table className="stack">
                  <thead><tr><th>Brand</th><th>Price</th><th>Rating</th><th>Sentiment</th><th>Voice</th><th>Latest move</th></tr></thead>
                  <tbody>
                    {[...s.competitors].sort((a, b) => b.share_of_voice - a.share_of_voice).map((b) => (
                      <tr key={b.name} className={b.is_you ? "me" : ""}>
                        <td data-l="Brand">{b.name}</td><td data-l="Price">{inr(b.price)}</td>
                        <td data-l="Rating">{b.rating}★</td><td data-l="Sentiment">{b.sentiment}</td>
                        <td data-l="Voice">{b.share_of_voice}%</td><td data-l="Latest move">{b.latest_move ?? "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </section>

        <section id="market" className="band alt">
          <div className="wrap">
            <h2>Where {s.brand.name} can grow next</h2>
            <p className="lede">Demand index per city against your current share. The gap is where the next rupee should go.</p>
            <div className="grid gap-6 lg:grid-cols-2">
              <div>
                <h3>Biggest white space, by city</h3>
                <p className="note">Red is demand, black is your share of it</p>
                <Bars fmt={(v) => `${Math.round(v)}`}
                  rows={s.market.cities.slice(0, 8).flatMap((c) => [[c.city, c.demand_index], ["your share", c.your_index, "k"]] as [string, number, "" | "k"][])} />
              </div>
              <div>
                <h3>Market size</h3>
                <Bars fmt={inrShort} rows={[["Total market", s.market.tam_inr], ["Serviceable", s.market.sam_inr, "g"], ["Obtainable in 12 months", s.market.som_inr, "k"]]} />
                <h3 className="mt-5">Demand by city tier</h3>
                <Bars fmt={(v) => `${Math.round(v)}`}
                  rows={s.market.tiers.flatMap((t) => [[`Tier ${t.tier}: demand`, t.demand_index], [`Tier ${t.tier}: your share`, t.your_index, "k"]] as [string, number, "" | "k"][])} />
                <h3 className="mt-5">Coming demand windows</h3>
                <Bars fmt={(v) => `${v.toFixed(1)}× demand`} rows={s.market.festivals.map((f) => [`${f.name}, ${f.when}`, f.multiplier, "g"])} />
              </div>
            </div>
          </div>
        </section>

        <Leads s={s} />

        <section id="actions" className="band alt">
          <div className="wrap">
            <h2>Next best actions</h2>
            <p className="lede">What to do this week, ranked by rupee impact.</p>
            <ol className="grid gap-3.5">
              {s.actions.map((a, i) => (
                <li key={a.title} className="card grid items-start gap-4 sm:grid-cols-[auto_minmax(0,1fr)_auto]">
                  <span className="text-3xl font-extrabold leading-none text-brand">{i + 1}</span>
                  <div><h3>{a.title}</h3><p className="mt-1 text-mute">{a.why}</p></div>
                  <div className="whitespace-nowrap text-xl font-extrabold sm:text-end">
                    +{inrShort(a.impact_inr)}<small className="block text-[13px] font-medium text-mute">{a.period}, estimated</small>
                  </div>
                </li>
              ))}
            </ol>
          </div>
        </section>
      </main>
      <footer className="wrap py-8 text-sm text-mute">Drishti · Phase 1. Figures are simulated until data sources are connected.</footer>
    </>
  );
}

function Kpi({ v, l }: { v: string; l: string }) {
  return <div className="kpi"><b>{v}</b><span>{l}</span></div>;
}

function FeedItem({ e, orderLabel }: { e: LiveEvent; orderLabel: string }) {
  const t = clock(new Date(e.ts));
  if (e.kind === "order")
    return <li><span className="tag o">{orderLabel}</span><span>{inr(e.amount_inr)} · {e.city}<br /><small className="note">{e.payment}</small></span><small className="note">{t}</small></li>;
  if (e.kind === "lead")
    return <li><span className="tag l">Lead</span><span>{e.name} · {e.city}<br /><small className="note">{e.source}, intent score {e.score}</small></span><small className="note">{t}</small></li>;
  return <li><span className="tag">Rival</span><span>{e.competitor}<br /><small className="note">{e.move}</small></span><small className="note">{t}</small></li>;
}

function Leads({ s }: { s: Snapshot }) {
  const [filter, setFilter] = useState("All");
  const sources = useMemo(() => ["All", ...new Set(s.leads.items.map((l) => l.source))], [s]);
  const rows = s.leads.items.filter((l) => filter === "All" || l.source === filter).sort((a, b) => b.score - a.score).slice(0, 10);
  const total = Object.values(s.leads.survey).reduce((a, b) => a + b, 0);
  const n = s.leads.nps;
  return (
    <section id="leads" className="band">
      <div className="wrap">
        <h2>Leads and live surveys</h2>
        <p className="lede">Every enquiry scored for intent, with a micro-survey asking browsers why they didn&apos;t buy.</p>
        <div className="mb-3.5 flex flex-wrap gap-2">
          {sources.map((x) => (
            <button key={x} className={`btn ${x === filter ? "on" : ""}`} onClick={() => setFilter(x)} aria-pressed={x === filter}>{x}</button>
          ))}
        </div>
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="scroll">
            <table className="stack">
              <thead><tr><th>Lead</th><th>Source</th><th>City</th><th>Score</th><th>Waiting</th></tr></thead>
              <tbody>
                {rows.map((l, i) => (
                  <tr key={`${l.name}${i}`}>
                    <td data-l="Lead">{l.name}</td><td data-l="Source">{l.source}</td><td data-l="City">{l.city}</td>
                    <td data-l="Score"><b className={l.score > 75 ? "up" : ""}>{l.score}</b></td>
                    <td data-l="Waiting" className={l.waiting_minutes > 120 ? "dn" : ""}>{waited(l.waiting_minutes)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div>
            <h3>“{s.leads.survey_question}”</h3>
            <p className="note">{num(total)} answers from people who left without buying</p>
            <Bars rows={Object.entries(s.leads.survey).map(([k, v]) => [k, (v / total) * 100])} fmt={(v) => `${Math.round(v)}%`} />
            <h3 className="mt-5">Net promoter score</h3>
            <Bars rows={[["Promoters", n.promoters, "k"], ["Passives", n.passives, "g"], ["Detractors", n.detractors]]} fmt={(v) => `${v}%`} />
          </div>
        </div>
      </div>
    </section>
  );
}

function Traffic({ values }: { values: number[] }) {
  const [ref, W] = useWidth<HTMLDivElement>();
  const H = 240, p = 30, mx = Math.max(...values) * 1.15;
  const X = (i: number) => p + (i / (values.length - 1)) * (W - p - 8);
  const Y = (v: number) => H - 22 - (v / mx) * (H - 40);
  const pts = values.map((v, i) => `${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join(" ");
  const last = values[values.length - 1];
  return (
    <div ref={ref}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Visitors per minute, now ${num(last)}`} className="block">
        <polygon points={`${X(0)},${H - 22} ${pts} ${X(values.length - 1)},${H - 22}`} fill="var(--color-brand)" opacity=".12" />
        <polyline points={pts} fill="none" stroke="var(--color-brand)" strokeWidth="2.5" />
        <circle cx={X(values.length - 1)} cy={Y(last)} r="5" fill="var(--color-brand)" />
        <text x={p} y={H - 4} fontSize="13" fill="currentColor" opacity=".6">60 min ago</text>
        <text x={W - 8} y={H - 4} textAnchor="end" fontSize="13" fill="currentColor" opacity=".6">now</text>
        <text x={X(values.length - 1) - 8} y={Y(last) - 12} textAnchor="end" fontSize="14" fontWeight="700" fill="currentColor">{num(last)} / min</text>
      </svg>
    </div>
  );
}

function PositionMap({ brands }: { brands: Rival[] }) {
  const [ref, W] = useWidth<HTMLDivElement>();
  const H = 380, p = 44;
  const prices = brands.map((b) => b.price);
  const mn = Math.min(...prices) * 0.92, mx = Math.max(...prices) * 1.05;
  const X = (v: number) => p + ((v - mn) / (mx - mn || 1)) * (W - p * 1.6);
  const Y = (v: number) => H - p - ((v - 30) / 65) * (H - p * 1.8);
  return (
    <div ref={ref}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Competitor map: price against customer sentiment" className="block">
        <line x1={p} y1={H - p} x2={W - 10} y2={H - p} stroke="currentColor" opacity=".3" />
        <line x1={p} y1={12} x2={p} y2={H - p} stroke="currentColor" opacity=".3" />
        <text x={W - 10} y={H - 12} textAnchor="end" fontSize="13" fill="currentColor" opacity=".7">Higher price →</text>
        <text x={p + 6} y={24} fontSize="13" fill="currentColor" opacity=".7">↑ Customers feel better</text>
        {[...brands].sort((a, b) => b.share_of_voice - a.share_of_voice).map((b) => {
          const x = X(b.price), y = Y(b.sentiment), r = 6 + b.share_of_voice * 1.1;
          return (
            <g key={b.name}>
              <circle cx={x} cy={y} r={r} fill={b.is_you ? "var(--color-brand)" : "var(--color-rival)"}
                fillOpacity={b.is_you ? 0.9 : 0.55} stroke="var(--color-ink)" strokeWidth={b.is_you ? 2 : 1} />
              <text x={x} y={y - r - 6} textAnchor="middle" fontSize="13" fontWeight={b.is_you ? 800 : 500} fill="currentColor">
                {b.name.length > 22 ? `${b.name.slice(0, 21)}…` : b.name}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
