#!/bin/sh
# Captures the tour screens from the iOS app in the simulator, light and dark,
# and writes them as AVIF + WebP to assets/screens/<lang>/.
#
#   scripts/capture-screens.sh fr      # or: en, es
#
# Needs Xcode, ../reliure-ios, and cwebp + avifenc (brew install webp libavif).
set -eu

LANG_CODE=${1:?usage: $0 fr|en|es}
case "$LANG_CODE" in
  fr) LOCALE=fr_CA ;;
  en) LOCALE=en_CA ;;
  es) LOCALE=es_MX ;;
  *) echo "unknown language: $LANG_CODE" >&2; exit 1 ;;
esac

SITE=$(cd "$(dirname "$0")/.." && pwd)
IOS=${IOS_REPO:-$SITE/../reliure-ios}
# A simulator name or UDID; a UDID keeps the capture off a simulator you're using.
DEVICE=${DEVICE:-iPhone 17 Pro}
UDID_PATTERN='[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}'
if echo "$DEVICE" | grep -qxE "$UDID_PATTERN"; then
  UDID=$DEVICE
else
  # "Name (" so « iPhone 17 Pro » doesn't pick « iPhone 17 Pro Max ».
  UDID=$(xcrun simctl list devices available | grep -F "    $DEVICE (" | grep -m1 -oE "$UDID_PATTERN")
fi
BUNDLE=ca.wibeset.Reliure
OUT=$SITE/assets/screens/$LANG_CODE
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# SKIP_BUILD=1 reuses the last build in $IOS/build.
[ -n "${SKIP_BUILD:-}" ] || xcodebuild -project "$IOS/Reliure.xcodeproj" -scheme Reliure -configuration Debug \
  -destination "platform=iOS Simulator,id=$UDID" -derivedDataPath "$IOS/build" build -quiet
xcrun simctl boot "$UDID" 2>/dev/null || true
xcrun simctl bootstatus "$UDID" >/dev/null
xcrun simctl install "$UDID" "$IOS/build/Build/Products/Debug-iphonesimulator/Reliure.app"
xcrun simctl status_bar "$UDID" override --time 9:41 --dataNetwork wifi --wifiMode active \
  --wifiBars 3 --cellularMode active --cellularBars 4 --batteryState charged --batteryLevel 100
trap 'xcrun simctl status_bar "$UDID" clear; rm -rf "$TMP"' EXIT

mkdir -p "$OUT"
# The sample books' real covers, downloaded once by the app repo's script.
COVERS=$IOS/build/sample-covers
[ -d "$COVERS" ] || "$IOS/Scripts/fetch-sample-covers.sh"
# A goal the sample library is on track for, so the goal card shows progress rather than an invitation.
GOAL=${GOAL:-20}
# The year in review's card shown: its covers.
YEAR_CARD=${YEAR_CARD:-9}
# Site name → app debug screen ("" is the home screen the app opens on).
# The site is dark only; APPEARANCES="light dark" captures both.
APPEARANCES=${APPEARANCES:-dark}
# SCREENS="detail:detail" recaptures only some.
SCREENS=${SCREENS:-"home: update:update bookcase:bookcase statistics:statistics milestones:milestones year:yearInReview"}
for pair in $SCREENS; do
  name=${pair%%:*} screen=${pair#*:}
  # The review is offered whatever the date, but only here: elsewhere it adds a banner.
  review=$([ "$name" = year ] && echo "$YEAR_CARD -yearInReviewYear $(date +%Y)" || true)
  for appearance in $APPEARANCES; do
    suffix=$([ "$appearance" = dark ] && echo -dark || true)
    xcrun simctl terminate "$UDID" "$BUNDLE" 2>/dev/null || true
    # A year of history fills the shelves, the statistics, the milestones and the year in review.
    xcrun simctl launch "$UDID" "$BUNDLE" -seedSampleData -seedYearInReview -inMemoryStore \
      -"readingGoal.$(date +%Y)" "$GOAL" -backupRemindersEnabled NO -appearance "$appearance" \
      -AppleLanguages "($LANG_CODE)" -AppleLocale "$LOCALE" ${screen:+-debugScreen "$screen"} $review \
      -sampleCoversDir "$COVERS" -statisticsPeriod month >/dev/null
    sleep "${WAIT:-5}"
    xcrun simctl io "$UDID" screenshot "$TMP/raw.png" >/dev/null 2>&1
    # 750 px wide covers the phone frame at 2x.
    sips -s format png --resampleWidth 750 "$TMP/raw.png" --out "$TMP/shot.png" >/dev/null
    cwebp -quiet -q 80 -m 6 -sharp_yuv "$TMP/shot.png" -o "$OUT/$name$suffix.webp"
    avifenc -q 60 -s 4 "$TMP/shot.png" "$OUT/$name$suffix.avif" >/dev/null
    echo "$OUT/$name$suffix"
  done
done
xcrun simctl terminate "$UDID" "$BUNDLE" 2>/dev/null || true
