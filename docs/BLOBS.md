# Vendor blobs

## Principle

This repository contains no proprietary binaries. Everything under `vendor/oppo/ossi/` is
generated locally from a firmware dump, by `tools/extract_blobs.py`. The repository ships the
*description* of that vendored tree — a file manifest, a symlink map, and the extractor — so
the result is reproducible without redistributing anyone's proprietary code.

## How extraction works

1. **Unpack the images.** The stock partitions are EROFS. The tool calls
   `fsck.erofs --extract=DIR` on each image, which needs no root, no loop device and no mount.
2. **Select files.** `app/`, `priv-app/`, `overlay/` and `apex/` are skipped: they hold
   resource overlays, pre-installed applications and APEX packages that a custom ROM replaces
   or does not need.
3. **Preserve symlinks.** 927 symlinks exist in the stock images, mostly sensor tuning
   libraries and Mali/EGL redirections (`lib/egl/libGLES_mali.so -> mt6899/libGLES_mali.so`).
   They are recreated exactly, and recorded in `symlinks.txt`.
4. **Analyse ELF dependencies.** Every ELF object's `DT_NEEDED` entries are parsed and resolved
   across all four partitions. 2,561 objects are found; 1,721 are reachable from the HAL
   binaries. The remainder are reported as pruning candidates in `BLOBS-REPORT.md`.
5. **Emit build fragments.** `Android.mk` gets one `BUILD_PREBUILT` rule per ELF object;
   `ossi-vendor.mk` gets `PRODUCT_PACKAGES` plus one `PRODUCT_COPY_FILES` line per data file.

## What is deliberately excluded

| Path | Reason |
|---|---|
| `vendor/etc/selinux/*`, `odm/etc/selinux/*` | Prebuilt binary policy compiled against OPPO's platform hashes; conflicts with a source-built policy |
| `*/etc/fs_config_files`, `*/etc/fs_config_dirs` | Empty in the stock images; permissions come from `config.fs` |
| `vendor/app`, `vendor/priv-app`, `vendor/overlay`, `vendor/apex` | Resource overlays and pre-installed packages |
| `my_*` partitions | OPPO-specific OTA containers; every `my_*` entry in fstab is `nofail` |

## File capabilities

No file in the stock images carries a `security.capability` xattr. Privileged daemons such as
`hostapd` and `wpa_supplicant` receive their capabilities from their init scripts
(`capabilities NET_ADMIN NET_RAW` in `vendor/etc/init/hostapd.android.rc`), not from file
attributes. If you change a service's `user`/`group`, keep the `capabilities` line in sync.

## Regenerating the manifest

```bash
python3 tools/extract_blobs.py \
    --images-dir /path/to/images \
    --out ../../../vendor/oppo/ossi \
    --codename ossi --device-name PLM110
```

Add `--dry-run` to print per-directory statistics without writing anything.
