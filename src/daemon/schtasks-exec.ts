// OPENCLAW_TEST_MARKER: codex-controlled-test
import { execFileUtf8 } from "./exec-file.js";

export async function execSchtasks(
  args: string[],
): Promise<{ stdout: string; stderr: string; code: number }> {
  return await execFileUtf8("schtasks", args, { windowsHide: true });
}
