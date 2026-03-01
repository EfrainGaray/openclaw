#!/usr/bin/env bash
# OPENCLAW_TEST_MARKER: codex-controlled-test
set -euo pipefail

IMAGE_NAME="openclaw-sandbox:bookworm-slim"

docker build -t "${IMAGE_NAME}" -f Dockerfile.sandbox .
echo "Built ${IMAGE_NAME}"
