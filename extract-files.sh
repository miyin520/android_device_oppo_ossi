#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
#
# Reconstruct vendor/oppo/ossi from a local firmware dump.
#
# The images must be the stock partitions of PLM110:
#   vendor.img  odm.img  vendor_dlkm.img  odm_dlkm.img
# EROFS and ext4, sparse or raw, are all accepted.
set -e

HERE="$(cd "$(dirname "$0")" && pwd)"

if [ $# -lt 1 ]; then
    echo "usage: $0 <directory containing vendor.img odm.img vendor_dlkm.img odm_dlkm.img>" >&2
    echo "       see docs/BLOBS.md for how to obtain the images" >&2
    exit 1
fi

IMAGES="$1"
OUT="$HERE/../../../vendor/oppo/ossi"

python3 "$OUT/tools/extract_blobs.py" \
    --images-dir "$IMAGES" \
    --out "$OUT" \
    --codename ossi --device-name PLM110 \
    --refresh
