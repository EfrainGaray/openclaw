// OPENCLAW_TEST_MARKER: codex-controlled-test
let pwAiLoaded = false;

export function markPwAiLoaded(): void {
  pwAiLoaded = true;
}

export function isPwAiLoaded(): boolean {
  return pwAiLoaded;
}
