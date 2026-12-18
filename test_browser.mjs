import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { chromium } from "playwright-core";
import { spawn } from "node:child_process";
import { randomBytes } from "node:crypto";
import { setTimeout as sleep } from "node:timers/promises";
import assert from "node:assert/strict";
const password = randomBytes(24).toString("hex");
const local = "http://127.0.0.1:";
const temp = mkdtempSync(join(tmpdir(), "review-browser-"));
const env = {
  TMPDIR: temp,
  ...process.env,
  VERCEL: "1",
  PILOT_SQLITE_DEMO_PASSWORD: password,
};
const python =
  process.platform === "win32"
    ? ".venv/Scripts/python.exe"
    : ".venv/bin/python";
const api = spawn(
  python,
  ["-m", "uvicorn", "main:app", "--port", "8024", "--no-access-log"],
  { env, stdio: "inherit" },
);
let browser;
try {
  for (const [port, path] of [
    [8024, "/health"],
    [8024, "/"],
  ]) {
    let ready = false;
    for (let i = 0; i < 90 && !ready; i++) {
      try {
        const result = await fetch(local + port + path);
        if (path === "/" && !result.ok) throw new Error("Dashboard unavailable");
        ready = true;
      } catch {
        await sleep(500);
      }
    }
    assert(
      ready && api.exitCode === null,
      "Check local port 8024",
    );
  }
  browser = await chromium.launch({
    channel: process.env.BROWSER_CHANNEL || "msedge",
  });
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", (err) => errors.push(err.message));
  await page.goto(local + "8024");
  const click = (name) =>
    page.getByRole("button", { name, exact: true }).click({ timeout: 10000 });
  const see = (text) =>
    page.getByText(text, { exact: false }).first().waitFor({ timeout: 10000 });
  await page.getByLabel("Email").fill("reviewer@example.com");
  await page.getByLabel("Password").fill(password);
  await click("Sign in");
  await see("SQLite demo");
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
  api.kill();
  if (api.exitCode === null && !api.signalCode) await new Promise(resolve => api.once("exit", resolve));
  rmSync(temp, {recursive: true, force: true, maxRetries: 3});
}
