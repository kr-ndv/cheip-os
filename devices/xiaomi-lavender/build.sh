#!/bin/sh
# Reproducibly build the upstream SDM660 kernel and lavender Shenchao
# device packages with pmbootstrap. This script never talks to a handset.
set -eu

PMBOOTSTRAP="${PMBOOTSTRAP:-pmbootstrap}"
JOBS="${PMBOOTSTRAP_JOBS:-2}"
TIMEOUT="${PMBOOTSTRAP_TIMEOUT:-3600}"
OUT_DIR="${OUT_DIR:-./lavender-build-output}"

pmb() {
    "$PMBOOTSTRAP" -j "$JOBS" -t "$TIMEOUT" "$@"
}

echo "== Select the confirmed lavender device and Shenchao panel variant =="
pmb config device xiaomi-lavender
pmb config kernel shenchao
pmb status | tee "$OUT_DIR-pmbootstrap-status.txt"

mkdir -p "$OUT_DIR"
pmb deviceinfo_parse --kernel shenchao xiaomi-lavender \
    | tee "$OUT_DIR/deviceinfo-shenchao.txt"

echo "== Build the Nura SDM660 kernel package =="
pmb build --arch aarch64 linux-postmarketos-qcom-sdm660

echo "== Build the lavender device and Shenchao variant packages =="
pmb build --arch aarch64 \
    device-xiaomi-lavender \
    device-xiaomi-lavender-kernel-shenchao

WORK_DIR="$(pmb config work | tail -n 1)"
find "$WORK_DIR/packages" -type f \
    \( -name 'linux-postmarketos-qcom-sdm660-*.apk' \
       -o -name 'device-xiaomi-lavender-*.apk' \) \
    -exec cp -t "$OUT_DIR" {} +

set -- "$OUT_DIR"/*.apk
[ -f "$1" ] || {
    echo "No expected APK packages were produced in $OUT_DIR" >&2
    exit 1
}

(
    cd "$OUT_DIR"
    sha512sum ./*.apk > SHA512SUMS
    printf '%s\n' \
        "device=xiaomi-lavender" \
        "kernel_variant=shenchao" \
        "architecture=aarch64" \
        "build_stage=kernel-and-device-packages" \
        "phone_writes=none" > BUILD-MANIFEST.txt
)

echo "Build packages and manifest are in: $OUT_DIR"
