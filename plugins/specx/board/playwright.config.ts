import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "e2e",
  // Every test uses port 8787, so the tests run one at a time.
  fullyParallel: false,
  workers: 1,
  reporter: "list",
  use: { headless: true },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
});
