import { expect, test } from "@playwright/test";

test("sign in, track a brand, see the live command centre", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));

  await page.goto("/brands");
  await expect(page).toHaveURL(/\/login/);

  const email = `e2e-${Date.now()}@example.com`;
  await page.getByLabel("Work email").fill(email);
  await page.getByRole("button", { name: "Email me a code" }).click();
  const code = (await page.locator("p.note b").textContent())!.trim();
  await page.getByLabel(/Code sent to/).fill(code);
  await page.getByRole("button", { name: "Sign in" }).click();

  await expect(page.getByRole("heading", { name: "Your brands" })).toBeVisible();
  await page.getByRole("link", { name: "Track your first brand" }).click();

  await page.getByLabel("Company or product").fill("Kesar saffron face serum");
  await page.getByRole("button", { name: "Find brand" }).click();
  await expect(page.getByLabel("Confirm category")).toHaveValue("skincare");
  await expect(page.getByText("Glowveda")).toBeVisible();

  await page.getByRole("button", { name: "Remove Pure Haldi" }).click();
  await page.getByLabel("Add a competitor").fill("Rival From Field Team");
  await page.getByRole("button", { name: "Add", exact: true }).click();
  await page.getByRole("button", { name: /Confirm and open/ }).click();

  await expect(page).toHaveURL(/\/brands\/[0-9a-f-]{36}$/);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Kesar saffron face serum ranks");
  await expect(page.getByText("Sample data.")).toBeVisible();
  // Confirmed competitors flow into the dashboard; removed ones do not.
  await expect(page.locator("#rivals table")).toContainText("Rival From Field Team");
  await expect(page.locator("#rivals table")).not.toContainText("Pure Haldi");
  // Live events stream in over SSE.
  await expect(page.locator(".feed li .tag").first()).toBeVisible({ timeout: 10_000 });
  await expect(page.getByText("Live ·")).toBeVisible();
  await expect(page.locator("#actions ol li")).toHaveCount(6);

  await page.goto("/brands");
  await expect(page.getByRole("link", { name: /Kesar saffron face serum/ })).toBeVisible();
  expect(errors).toEqual([]);
});

test("a signed-in user cannot open another workspace's brand", async ({ page, request }) => {
  const otherEmail = `other-${Date.now()}@example.com`;
  const other = await request.post("/api/auth/code", { data: { email: otherEmail } });
  const v = await request.post("/api/auth/verify", { data: { email: otherEmail, code: (await other.json()).dev_code } });
  const token = (await v.json()).token;
  const b = await request.post("/api/v1/brands", {
    data: { name: "Private brand", category: "snacks" }, headers: { Authorization: `Bearer ${token}` },
  });
  const brandId = (await b.json()).id;

  const me = `viewer-${Date.now()}@example.com`;
  const c = await (await page.request.post("/api/auth/code", { data: { email: me } })).json();
  await page.request.post("/api/auth/verify", { data: { email: me, code: c.dev_code } });
  await page.goto(`/brands/${brandId}`);
  await expect(page.getByRole("heading", { name: "Brand not found" })).toBeVisible();
});
