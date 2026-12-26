#!/usr/bin/env bash
set -euo pipefail

# Vercel does not include Flutter. Install the same stable channel used
# by our GitHub Actions Flutter CI, then compile the Flutter web frontend.
FLUTTER_SDK_DIR="${FLUTTER_SDK_DIR:-$PWD/.vercel-flutter-sdk}"
if [ ! -x "$FLUTTER_SDK_DIR/bin/flutter" ]; then
  git clone --depth 1 --branch stable https://github.com/flutter/flutter.git "$FLUTTER_SDK_DIR"
fi
export PATH="$FLUTTER_SDK_DIR/bin:$PATH"
export CI=true

flutter --version
flutter config --no-analytics
flutter pub get
defines=()
if [[ -n "${AI_PLANNER_API_URL:-}" ]]; then
  # Story requests derive /api/story from this origin. Reject malformed or
  # insecure settings before producing a deployment with broken AI features.
  if [[ ! "$AI_PLANNER_API_URL" =~ ^https://[A-Za-z0-9.-]+(:[0-9]+)?/api/plan$ ]]; then
    echo "AI_PLANNER_API_URL must be an HTTPS URL ending in /api/plan." >&2
    exit 1
  fi
  defines+=("--dart-define=AI_PLANNER_API_URL=$AI_PLANNER_API_URL")
fi
flutter build web --release --base-href / "${defines[@]}"
