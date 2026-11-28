# SPDX-License-Identifier: Apache-2.0
#!/bin/bash
# 从固件镜像重新提取 blob 到 vendor/oppo/ossi
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
IMAGES="${1:-/storage/emulated/0/Documents/advanced/Image}"
OUT="$HERE/../../../vendor/oppo/ossi"
python3 "$OUT/tools/extract_blobs.py" --images-dir "$IMAGES" --out "$OUT" \
    --codename ossi --device-name PLM110 --refresh
