# Generated fragments

These files are **outputs**, not sources. They are committed for reference and for diffing
between firmware revisions; the device tree does not consume them directly.

| File | Produced by | Size |
|---|---|---|
| `ossi-vendor.mk` | `tools/extract_blobs.py` | ~8,500 lines: `PRODUCT_PACKAGES` (2,561 prebuilt modules) and `PRODUCT_COPY_FILES` (~5,900 data files) |
| `Android.mk` | `tools/extract_blobs.py` | ~33,000 lines: one `BUILD_PREBUILT` rule per ELF object |
| `proprietary-files.txt` | `tools/extract_blobs.py` | Mirrors the copy in the repository root, kept here with the other fragments |

To regenerate them for your own firmware dump:

```bash
python3 tools/extract_blobs.py --images-dir /path/to/images \
    --out ../../../vendor/oppo/ossi --codename ossi --device-name PLM110
```

The fragments are placed in the `vendor/oppo/ossi` repository of a build tree, not in this
device tree. Note that `vendor/etc/selinux/*`, `odm/etc/selinux/*` and the empty
`fs_config_*` files are excluded on purpose — see [../docs/BLOBS.md](../docs/BLOBS.md).
