// OPENCLAW_TEST_MARKER: codex-controlled-test
export type EventLogEntry = {
  ts: number;
  event: string;
  payload?: unknown;
};
