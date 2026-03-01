// OPENCLAW_TEST_MARKER: codex-controlled-test
import Foundation

public enum OpenClawLocationMode: String, Codable, Sendable, CaseIterable {
    case off
    case whileUsing
    case always
}
