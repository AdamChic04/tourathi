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
  defines+=("--dart-define=AI_PLANNER_API_URL=$AI_PLANNER_API_URL")
fi
flutter build web --release --base-href / "${defines[@]}"

# Preserve the standalone 3D/AR experience and native model files in the static build.
mkdir -p build/web/ar
cp -a web/ar/. build/web/ar/
test -s build/web/ar/index.html
test -s build/web/ar/hercules.glb
test -s build/web/ar/hercules-poster.webp
test -s build/web/ar/vendor/model-viewer-4.4.0.min.js
