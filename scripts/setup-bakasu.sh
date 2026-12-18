#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
COMMIT="${1:-8b98ae9133db451b18069e162fd888742f7d2dd3}"
DEST="$ROOT/KernelSU"
DRIVER_DIR="$ROOT/drivers"

if [[ ! "$COMMIT" =~ ^[0-9a-f]{40}$ ]]; then
  echo "Expected a full BakaSU commit SHA, got: $COMMIT" >&2
  exit 2
fi

if [[ ! -d "$DEST/.git" ]]; then
  rm -rf "$DEST"
  git clone --filter=blob:none https://github.com/Baka-SU/BakaSU.git "$DEST"
fi

git -C "$DEST" fetch --depth=1 origin "$COMMIT"
git -C "$DEST" checkout --detach "$COMMIT"

test -f "$DEST/kernel/Kconfig"
test -f "$DEST/kernel/Makefile"
mkdir -p "$DRIVER_DIR"
ln -sfn ../KernelSU/kernel "$DRIVER_DIR/kernelsu"

grep -qF 'obj-$(CONFIG_KSU) += kernelsu/' "$DRIVER_DIR/Makefile" || \
  printf '\nobj-$(CONFIG_KSU) += kernelsu/\n' >> "$DRIVER_DIR/Makefile"
grep -qF 'source "drivers/kernelsu/Kconfig"' "$DRIVER_DIR/Kconfig" || \
  printf '\nsource "drivers/kernelsu/Kconfig"\n' >> "$DRIVER_DIR/Kconfig"

echo "BakaSU kernel source pinned to $COMMIT"
