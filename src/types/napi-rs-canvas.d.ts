// OPENCLAW_TEST_MARKER: codex-controlled-test
declare module "@napi-rs/canvas" {
  export type Canvas = {
    toBuffer(type?: string): Buffer;
  };

  export function createCanvas(width: number, height: number): Canvas;
}
