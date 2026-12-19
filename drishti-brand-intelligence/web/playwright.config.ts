import { defineConfig } from "@playwright/test";

// Expects the API on :8000 (DRISHTI_DEV_ECHO_OTP=true) and `next start` on :3000. See ../README.md.
export default defineConfig({
  testDir: "e2e",
  timeout: 60_000,
  use: { baseURL: process.env.E2E_BASE_URL ?? "http://localhost:3000", trace: "off" },
});
