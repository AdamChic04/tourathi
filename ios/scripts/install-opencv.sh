#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
url="https://github.com/opencv/opencv/releases/download/4.12.0/opencv-4.12.0-ios-framework.zip"
curl --fail --location --retry 3 "$url" -o "$tmp/opencv.zip"
echo '86b42c9f141cd9169b91be2fc380b0e556a88a95c98ccc8e7aef8349ab74cf70  '"$tmp/opencv.zip" | shasum -a 256 -c -
unzip -q "$tmp/opencv.zip" -d "$tmp"
framework="$(find "$tmp" -type d -name opencv2.framework | head -n 1)"
test -n "$framework"
mkdir -p Frameworks
cp -R "$framework" Frameworks/
test -f Frameworks/opencv2.framework/Headers/core.hpp
cat > Flutter/AutomaticAR.local.xcconfig <<'CONFIG'
OTHER_SWIFT_FLAGS = $(inherited) -DTOURATHI_AUTOMATIC_AR
FRAMEWORK_SEARCH_PATHS = $(inherited) "$(PROJECT_DIR)/Frameworks"
OTHER_LDFLAGS = $(inherited) -framework opencv2 -framework Accelerate -framework AVFoundation -framework CoreMedia -framework CoreVideo -framework CoreGraphics -framework ImageIO -framework QuartzCore -lz -lc++
CONFIG
