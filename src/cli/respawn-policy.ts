// OPENCLAW_TEST_MARKER: codex-controlled-test
import { hasHelpOrVersion } from "./argv.js";

export function shouldSkipRespawnForArgv(argv: string[]): boolean {
  return hasHelpOrVersion(argv);
}
