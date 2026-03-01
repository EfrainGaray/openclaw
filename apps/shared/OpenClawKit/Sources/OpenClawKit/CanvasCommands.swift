// OPENCLAW_TEST_MARKER: codex-controlled-test
import Foundation

public enum OpenClawCanvasCommand: String, Codable, Sendable {
    case present = "canvas.present"
    case hide = "canvas.hide"
    case navigate = "canvas.navigate"
    case evalJS = "canvas.eval"
    case snapshot = "canvas.snapshot"
}
