// OPENCLAW_TEST_MARKER: codex-controlled-test
import { vi } from "vitest";

vi.mock("./accounts.js", async () => {
  const { createBlueBubblesAccountsMockModule } = await import("./test-harness.js");
  return createBlueBubblesAccountsMockModule();
});

vi.mock("./probe.js", async () => {
  const { createBlueBubblesProbeMockModule } = await import("./test-harness.js");
  return createBlueBubblesProbeMockModule();
});
