const IN = "en-IN";

export const num = (n: number) => Math.round(n).toLocaleString(IN);
export const inr = (n: number) => `₹${num(n)}`;

/** Indian short form: ₹4.2 L, ₹1.3 Cr, ₹4,200 Cr. */
export function inrShort(n: number): string {
  if (n >= 1e10) return `₹${num(n / 1e7)} Cr`;
  if (n >= 1e7) return `₹${(n / 1e7).toFixed(1)} Cr`;
  if (n >= 1e5) return `₹${(n / 1e5).toFixed(1)} L`;
  return inr(n);
}

export function ordinal(n: number): string {
  const t = n % 100;
  return n + (t > 10 && t < 14 ? "th" : ["th", "st", "nd", "rd"][n % 10] ?? "th");
}

export const clock = (d = new Date()) =>
  d.toLocaleTimeString(IN, { hour: "2-digit", minute: "2-digit", second: "2-digit", timeZone: "Asia/Kolkata" });

export function waited(min: number): string {
  return min < 60 ? `${min} min` : `${Math.floor(min / 60)} h ${min % 60} min`;
}
