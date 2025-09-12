import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    environment: "jsdom",
    setupFiles: ["./vitest.setup.ts"],
    globals: true,
    reporters: ["default"],
    snapshotFormat: {
      escapeString: true,
      printBasicPrototype: true
    }
  }
});
