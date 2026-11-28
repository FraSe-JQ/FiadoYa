import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./e2e",
  testMatch: "ui-dismiss.spec.ts",
  workers: 1,
  outputDir: "../.local/ui-dismiss-tests",
  reporter: "list",
  use: {
    baseURL: "http://localhost:4200",
    headless: true,
    hasTouch: true,
    viewport: { width: 1440, height: 1000 },
  },
});
