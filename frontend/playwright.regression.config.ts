import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./e2e",
  testMatch: "simulation-regression.spec.ts",
  workers: 1,
  outputDir: "../.local/simulation-regression",
  reporter: "list",
  use: {
    baseURL: "http://localhost:4210",
    headless: true,
    viewport: { width: 1440, height: 1000 },
  },
  webServer: {
    command: "npx ng serve --host 127.0.0.1 --port 4210",
    url: "http://localhost:4210",
    reuseExistingServer: false,
    timeout: 120000,
  },
});
