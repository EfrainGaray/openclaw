// OPENCLAW_TEST_MARKER: codex-controlled-test
import { installTestEnv } from "./test-env";

export default async () => {
  const { cleanup } = installTestEnv();
  return () => cleanup();
};
