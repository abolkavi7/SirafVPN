#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
: "${ANDROID_HOME:?Set ANDROID_HOME to the Android SDK}"
ndk=$(awk -F'"' '/ndkVersion *=/{print $2;exit}' app/android/app/build.gradle.kts)
export ANDROID_NDK_HOME="${ANDROID_NDK_HOME:-$ANDROID_HOME/ndk/$ndk}"
test -d "$ANDROID_NDK_HOME" || { echo "Missing NDK $ANDROID_NDK_HOME" >&2; exit 1; }
export PATH="$(go env GOPATH)/bin:$PATH"
for tool in java go gomobile gobind flutter; do
  command -v "$tool" >/dev/null || { echo "Install $tool" >&2; exit 1; }
done
version=$(awk '/^version:/{split($2,v,/[+]/);print v[1]}' app/pubspec.yaml)
test -n "$version"
mkdir -p app/android/app/libs dist
(cd core && gomobile bind -target=android -androidapi 24 -trimpath \
 -ldflags "-s -w -X siraf.local/vpn/core/internal/version.Current=$version" \
 -o "$root/app/android/app/libs/core.aar" ./mobile)
(cd app && (flutter pub get --offline || flutter pub get) &&
 flutter build apk --release --no-pub --dart-define="APP_VERSION=$version")
cp app/build/app/outputs/flutter-apk/app-release.apk "dist/Siraf-VPN-$version-android.apk"
