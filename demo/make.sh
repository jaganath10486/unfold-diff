#!/usr/bin/env bash
# Makes a small shop with two changes to explain, in a new folder.
#   ./demo/make.sh [folder]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
shop="${1:-tiny-shop}"

[[ ! -e "$shop" ]] || { echo "$shop already exists. Give another folder." >&2; exit 1; }
mkdir -p "$shop"
cp -R "$here/start/." "$shop"
cd "$shop"
git init -q -b main

# The identity is only for these commits, so nobody's own settings are used or changed.
save() {
  git add -A
  git -c user.name=demo -c user.email=demo@example.com -c commit.gpgsign=false commit -qm "$1"
}
save "Tiny shop"
git apply "$here/1-coupons.patch"
save "Accept coupons at checkout"
git apply "$here/2-free-shipping.patch"
save "Keep free shipping when a coupon is used"

echo "Ready in $PWD"
git log --oneline
