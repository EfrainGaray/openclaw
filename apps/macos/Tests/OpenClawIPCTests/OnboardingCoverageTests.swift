// OPENCLAW_TEST_MARKER: codex-controlled-test
import Testing
@testable import OpenClaw

@Suite(.serialized)
@MainActor
struct OnboardingCoverageTests {
    @Test func exerciseOnboardingPages() {
        OnboardingView.exerciseForTesting()
    }
}
