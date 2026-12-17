import { chromium } from "playwright-core";
import { spawn } from "node:child_process";
import { randomBytes } from "node:crypto";
import { setTimeout as sleep } from "node:timers/promises";
import assert from "node:assert/strict";
const password = randomBytes(24).toString("hex");
const local = "http://127.0.0.1:";
const env = {
  ...process.env,
  DATABASE_URL: "sqlite://",
  DEMO: "1",
  PILOT_PROMPT: "offline",
  PILOT_STAFF_PASSWORD: password,
  NEXT_TELEMETRY_DISABLED: "1",
};
delete env.VERCEL;
delete env.SUPABASE_URL;
const python =
  process.platform === "win32"
    ? ".venv/Scripts/python.exe"
    : ".venv/bin/python";
const api = spawn(
  python,
  ["-m", "uvicorn", "server:app", "--port", "8024", "--no-access-log"],
  { env, stdio: "inherit" },
);
const web = spawn(
  process.execPath,
  ["node_modules/next/dist/bin/next", "start", "-H", "127.0.0.1", "-p", "3024"],
  { env: { ...process.env, NEXT_TELEMETRY_DISABLED: "1" }, stdio: "inherit" },
);
let browser;
try {
  for (const [port, path] of [
    [8024, "/health"],
    [3024, "/"],
  ]) {
    let ready = false;
    for (let i = 0; i < 90 && !ready; i++) {
      try {
        await fetch(local + port + path);
        ready = true;
      } catch {
        await sleep(500);
      }
    }
    assert(
      ready && api.exitCode === null && web.exitCode === null,
      "Check local ports 8024 and 3024",
    );
  }
  browser = await chromium.launch({
    channel: process.env.BROWSER_CHANNEL || "msedge",
  });
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", (err) => errors.push(err.message));
  // next start doesn't provide the Vercel Python runtime. Substitute the local ASGI process.
  await page.route("**/api/pilot?*", async (route) =>
    route.fulfill({
      response: await route.fetch({
        url: route.request().url().replace(":3024/", ":8024/"),
      }),
    }),
  );
  await page.goto(local + "3024");
  const click = (name) =>
    page.getByRole("button", { name, exact: true }).click({ timeout: 10000 });
  const see = (text) =>
    page.getByText(text, { exact: false }).first().waitFor({ timeout: 10000 });
  await page.getByLabel("Email").fill("staff@example.com");
  await page.getByLabel("Password").fill(password);
  await click("Sign in");
  await click("New lead");
  await click("Qualify lead");
  await page.locator(".slot").first().click({ timeout: 10000 });
  await see("Open Google Calendar draft");
  assert.match(
    await page.locator("a").first().getAttribute("href"),
    /Asia%2FKolkata/,
  );
  for (const [preset, status] of [
    ["Warm", "follow up sent"],
    ["Cold", "parked"],
    ["Unclear", "awaiting reply"],
  ]) {
    await click(preset);
    await click("Qualify lead");
    await see(status);
  }
  await click("Advance all leads 24 hours");
  await see("Low confidence");
  await click("Handoff");
  await click("Qualify lead");
  await see("Sensitive or human request");
  await page.locator("aside button").filter({ hasText: "Review" }).click();
  await page.getByLabel("Reviewer note").first().fill("Handled by staff");
  await page.getByRole("button", { name: "Resolve" }).first().click();
  await click("CRM");
  await see("Recent enquiries");
  await click("Evaluation");
  await see("ollama-v1");
  await click("Operations");
  await see("failed intakes");
  await click("Overview");
  await page.setViewportSize({ width: 390, height: 844 });
  assert(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await page.locator(".mobile").click();
  await click("Sign out");
  await see("Staff sign in");
  assert.deepEqual(errors, []);
  console.log("Browser checks passed");
} finally {
  await browser?.close();
  web.kill();
  api.kill();
}
