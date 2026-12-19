import type { NextConfig } from "next";

const API = process.env.DRISHTI_API_URL ?? "http://localhost:8000";

const config: NextConfig = {
  output: "standalone",
  // The browser only ever talks to this origin; /api/* is proxied to the FastAPI service.
  // That keeps the session cookie first-party and means the API needs no CORS.
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${API}/:path*` }];
  },
  async headers() {
    return [{
      source: "/:path*",
      headers: [
        { key: "X-Frame-Options", value: "DENY" },
        { key: "X-Content-Type-Options", value: "nosniff" },
        { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
      ],
    }];
  },
};

export default config;
