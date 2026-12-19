export type Category = { key: string; label: string; price_low: number; price_high: number };

export type Entity = { id?: string; type: string; ref: string; verified: boolean; source: string; note?: string };
export type Competitor = {
  id?: string; name: string; typical_price: number | null; strength: number; reasons: string[]; source: string;
};

export type Candidate = {
  name: string; slug: string; category: string | null; category_label: string | null;
  category_confidence: number; category_alternatives: string[];
  price_low: number | null; price_high: number | null;
  entities: Entity[]; competitors: Competitor[];
  provenance: { sources: string[]; note: string };
};

export type Brand = {
  id: string; name: string; slug: string; category: string; category_label: string;
  price_low: number | null; price_high: number | null; created_at: string;
  entities: Entity[]; competitors: Competitor[];
};

export type Rival = {
  name: string; price: number; rating: number; sentiment: number; share_of_voice: number;
  latest_move: string | null; is_you: boolean;
};

export type Lead = { name: string; source: string; city: string; score: number; waiting_minutes: number };

export type Snapshot = {
  brand: { id: string; name: string; category: string; category_label: string };
  generated_at: string;
  provenance: { mode: "simulated" | "live" | "mixed"; note: string };
  pulse: {
    on_site_now: number; clicks_today: number; orders_today: number; order_label: string;
    conversion_pct: number; revenue_today_inr: number; leads_today: number;
    visitors_per_minute: number[];
    funnel: { stage: string; value: number }[];
    payment_mix_pct: Record<string, number>;
    traffic_sources_pct: Record<string, number>;
  };
  rankings: {
    brand_rank_index: number;
    channels: { channel: string; rank: number; change_24h: number; history_14d: number[]; share_of_shelf: number; leader: string }[];
  };
  competitors: Rival[];
  market: {
    tam_inr: number; sam_inr: number; som_inr: number;
    cities: { city: string; tier: number; demand_index: number; your_index: number; gap: number }[];
    tiers: { tier: number; demand_index: number; your_index: number }[];
    festivals: { name: string; when: string; multiplier: number }[];
  };
  leads: {
    items: Lead[]; survey: Record<string, number>; survey_question: string;
    nps: { promoters: number; passives: number; detractors: number };
  };
  actions: { title: string; why: string; impact_inr: number; period: string; evidence: string }[];
};

export type LiveEvent =
  | { seq: number; ts: string; kind: "order"; city: string; amount_inr: number; payment: string }
  | ({ seq: number; ts: string; kind: "lead" } & Lead)
  | { seq: number; ts: string; kind: "competitor_move"; competitor: string; move: string };
