import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "e2e",
  // Each test uses its own mock folder in the page, so the tests can run in parallel.
  fullyParallel: true,
  reporter: "list",
  use: { headless: true },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
});
