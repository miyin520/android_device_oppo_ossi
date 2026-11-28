#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
extract_blobs.py — 从 OPPO/MTK 的 EROFS 分区镜像提取第三方系统（AOSP/Lineage）所需的闭源 blob。

  python3 extract_blobs.py --images-dir <镜像目录> --out <vendor/oppo/<codename>> \
                          [--cache DIR] [--codename ossi] [--device-name PLM110] \
                          [--partitions vendor odm vendor_dlkm odm_dlkm] \
                          [--dry-run] [--refresh] [--key]

流程:
  1) fsck.erofs --extract 展开镜像（不需要 root / 不需要 mount / 不需要 loop 设备）
  2) 遍历分区树挑选文件（默认排除 app/ priv-app/ overlay/ apex/）
  3) 拷贝到 <out>/proprietary/<partition>/<path>，保留权限与符号链接
  4) 解析 ELF 的 DT_NEEDED 做可达性分析（哪些 blob 真被 HAL 引用、哪些可裁）
  5) 生成 proprietary-files.txt / Android.mk / <codename>-vendor.mk / symlinks.txt /
     extract-files.sh / BLOBS-REPORT.md
"""
import argparse
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from collections import defaultdict

EXCLUDE_TOP = {"app", "priv-app", "overlay", "apex"}
PART_VAR = {
    "vendor": "$(TARGET_COPY_OUT_VENDOR)",
    "odm": "$(TARGET_COPY_OUT_ODM)",
    "vendor_dlkm": "$(TARGET_COPY_OUT_VENDOR_DLKM)",
    "odm_dlkm": "$(TARGET_COPY_OUT_ODM_DLKM)",
    "system": "$(TARGET_COPY_OUT_SYSTEM)",
    "system_ext": "$(TARGET_COPY_OUT_SYSTEM_EXT)",
    "product": "$(TARGET_COPY_OUT_PRODUCT)",
}
SANITIZE = re.compile(r"[^a-zA-Z0-9_]")


def ensure_extracted(part, img, cache, refresh=False):
    out = os.path.join(cache, part)
    stamp = os.path.join(cache, "." + part + ".done")
    if not refresh and os.path.isfile(stamp):
        return out
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(cache, exist_ok=True)
    print(f"[erofs] {part}: {img}", flush=True)
    r = subprocess.run(["fsck.erofs", "--extract=" + out, img],
                       capture_output=True, text=True)
    if not os.path.isdir(out):
        sys.exit(f"[fatal] fsck.erofs 失败 {part}: {r.stderr.strip()}")
    open(stamp, "w").write("ok\n")
    return out


# --------------------------------------------------------------- ELF
def parse_elf(path):
    """返回 {type: so|exe, needed:[...], bits:32|64} 或 None"""
    try:
        with open(path, "rb") as f:
            eh = f.read(64)
            if len(eh) < 52 or eh[:4] != b"\x7fELF":
                return None
            is64 = eh[4] == 2
            end = "<" if eh[5] == 1 else ">"
            if is64:
                e_type, = struct.unpack_from(end + "H", eh, 16)
                e_phoff, = struct.unpack_from(end + "Q", eh, 32)
                e_phentsize, e_phnum = struct.unpack_from(end + "HH", eh, 54)
            else:
                e_type, = struct.unpack_from(end + "H", eh, 16)
                e_phoff, = struct.unpack_from(end + "I", eh, 28)
                e_phentsize, e_phnum = struct.unpack_from(end + "HH", eh, 42)
            if e_type not in (2, 3):
                return None
            f.seek(e_phoff)
            ph = f.read(e_phentsize * e_phnum)
            loads, dyn = [], None
            for i in range(e_phnum):
                o = i * e_phentsize
                p_type, = struct.unpack_from(end + "I", ph, o)
                if is64:
                    p_offset, p_vaddr, _, p_filesz = struct.unpack_from(end + "QQQQ", ph, o + 8)
                else:
                    p_offset, p_vaddr, _, p_filesz = struct.unpack_from(end + "IIII", ph, o + 4)
                if p_type == 1:
                    loads.append((p_vaddr, p_offset, p_filesz))
                elif p_type == 2:
                    dyn = (p_offset, p_filesz)
            needed = []
            if dyn:
                f.seek(dyn[0])
                raw = f.read(dyn[1])
                entsz = 16 if is64 else 8
                fmt = end + ("qQ" if is64 else "iI")
                tags = defaultdict(list)
                for o in range(0, len(raw) - entsz + 1, entsz):
                    tag, val = struct.unpack_from(fmt, raw, o)
                    if tag == 0:
                        break
                    tags[tag].append(val)
                strtab = tags[5][0] if tags[5] else None
                for off in tags[1]:
                    if strtab is None:
                        break
                    for vaddr, poff, fsz in loads:
                        if vaddr <= strtab + off < vaddr + fsz:
                            f.seek(poff + (strtab + off - vaddr))
                            buf = b""
                            while True:
                                c = f.read(1)
                                if not c or c == b"\x00":
                                    break
                                buf += c
                            needed.append(buf.decode("utf-8", "replace"))
                            break
            return {"type": "so" if e_type == 3 else "exe",
                    "needed": needed, "bits": 64 if is64 else 32}
    except Exception:
        return None


def mod_name(stem):
    n = SANITIZE.sub("_", stem)
    return "_" + n if n[:1].isdigit() else n


def lib_stem(base):
    m = re.match(r"^(.*?)\.so(\.\d+)*$", base)
    return m.group(1) if m else base


def uniq(name, used, key):
    if name not in used or used[name] == key:
        used[name] = key
        return name
    bits = "_32" if key[2] == 32 else "_64"
    cand = name + bits
    i = 2
    while cand in used and used[cand] != key:
        cand = f"{name}{bits}{i}"
        i += 1
    used[cand] = key
    return cand


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default=None,
                    help="unpack cache directory (default: $TMPDIR/extract-blobs-cache)")
    ap.add_argument("--codename", default="ossi")
    ap.add_argument("--device-name", default="PLM110")
    ap.add_argument("--partitions", nargs="+", default=["vendor", "odm", "vendor_dlkm", "odm_dlkm"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--skip-copy", action="store_true")
    a = ap.parse_args()
    if not a.cache:
        a.cache = os.path.join(tempfile.gettempdir(), "extract-blobs-cache")

    out = os.path.abspath(a.out)
    prop = os.path.join(out, "proprietary")
    tree_rel = f"vendor/oppo/{a.codename}"

    roots = {}
    for p in a.partitions:
        img = os.path.join(a.images_dir, p + ".img")
        if not os.path.isfile(img):
            print(f"[skip] {img} 不存在")
            continue
        roots[p] = ensure_extracted(p, img, a.cache, a.refresh)

    # ---------------- 收集 + 分类
    files = []          # (part, rel)
    for p, root in roots.items():
        for dp, dns, fns in os.walk(root):
            rel = os.path.relpath(dp, root)
            if rel == ".":
                dns[:] = [d for d in dns if d not in EXCLUDE_TOP]
                rel = ""
            for fn in fns:
                files.append((p, os.path.join(rel, fn) if rel else fn))
    files.sort()

    def link_ok(target, part, rel):
        """符号链接是否能在设备上解析（绝对路径按分区根查找）"""
        if target.startswith("/"):
            t = target.lstrip("/")
            for p2 in roots:
                if t == p2 or t.startswith(p2 + "/"):
                    rest = t[len(p2):].lstrip("/")
                    return os.path.exists(os.path.join(roots[p2], rest))
            return False
        cand = os.path.normpath(os.path.join(os.path.dirname(rel), target))
        if not cand.startswith(".."):
            if os.path.exists(os.path.join(roots[part], cand)):
                return True
        return os.path.exists(os.path.realpath(os.path.join(roots[part], rel)))

    kind = {}           # (part,rel) -> dict
    for p, r in files:
        full = os.path.join(roots[p], r)
        if os.path.islink(full):
            tgt = os.readlink(full)
            kind[(p, r)] = {"type": "link", "target": tgt,
                            "broken": not link_ok(tgt, p, r)}
            continue
        e = parse_elf(full)
        if e:
            if r.startswith("bin/"):
                e["type"] = "exe"
            kind[(p, r)] = e
        else:
            kind[(p, r)] = {"type": "data"}

    elf = {k: v for k, v in kind.items() if v["type"] in ("so", "exe")}
    links = {k: v for k, v in kind.items() if v["type"] == "link"}

    # ---------------- 依赖可达性
    provided = defaultdict(list)
    for (p, r), v in elf.items():
        if v["type"] == "so":
            provided[os.path.basename(r)].append((p, r))
    names = set(provided)
    seeds = [k for k in elf if k[1].startswith("bin/") or "/hw/" in k[1]]
    seen, stack = set(seeds), list(seeds)
    missing = defaultdict(set)
    while stack:
        k = stack.pop()
        for need in elf[k]["needed"]:
            if need in names:
                for pr in provided[need]:
                    if pr not in seen:
                        seen.add(pr)
                        stack.append(pr)
            else:
                missing[need].add(k[1])

    stats = defaultdict(lambda: [0, 0])
    total = 0
    for p, r in files:
        full = os.path.join(roots[p], r)
        sz = 0 if os.path.islink(full) else os.path.getsize(full)
        total += sz
        stats[(p, r.split("/")[0] if "/" in r else "(root)")][0] += 1
        stats[(p, r.split("/")[0] if "/" in r else "(root)")][1] += sz

    n_broken = sum(1 for v in links.values() if v["broken"])
    print(f"[plan] 文件 {len(files)} / {total/2**30:.2f} GiB；ELF {len(elf)}（可达 {len(seen)}）"
          f"；符号链接 {len(links)}（悬空 {n_broken}）；未解析依赖 {len(missing)}")
    if a.dry_run:
        for (p, top), (n, sz) in sorted(stats.items()):
            print(f"  {p}/{top:<22} {n:5d}  {sz/2**20:8.1f} MiB")
        return

    # ---------------- 拷贝
    if a.skip_copy and os.path.isdir(prop):
        print("[copy] 复用已有 proprietary/，跳过拷贝")
    else:
      if os.path.isdir(prop):
        shutil.rmtree(prop)
      for p, r in files:
        src = os.path.join(roots[p], r)
        dst = os.path.join(prop, p, r)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.islink(src):
            if os.path.lexists(dst):
                os.unlink(dst)
            os.symlink(os.readlink(src), dst)
        else:
            shutil.copy2(src, dst)

    # ---------------- proprietary-files.txt
    with open(os.path.join(out, "proprietary-files.txt"), "w") as f:
        f.write(f"# OPPO {a.device_name} ({a.codename}) — ColorOS/Android 15 / mt6899\n")
        f.write("# 重新提取: ./extract-files.sh [镜像目录]\n")
        cur = None
        for p, r in files:
            if p != cur:
                f.write(f"\n# ---- {p}\n")
                cur = p
            v = kind[(p, r)]
            tail = f"   # -> {v['target']}" if v["type"] == "link" else ""
            f.write(f"{p}/{r}{tail}\n")

    # ---------------- symlinks.txt
    with open(os.path.join(out, "symlinks.txt"), "w") as f:
        f.write("# partition/path -> target（构建时需在镜像里还原成符号链接）\n")
        for (p, r), v in sorted(links.items()):
            f.write(f"{p}/{r} -> {v['target']}{'   [broken]' if v['broken'] else ''}\n")

    # ---------------- Android.mk（ELF 预编译模块）
    used = {}
    mods = []
    mk = [f"# 自动生成: tools/extract_blobs.py — OPPO {a.device_name} ({a.codename})",
          "# 仅包含 ELF（.so / 可执行文件）；etc、firmware 等由 <codename>-vendor.mk 用 PRODUCT_COPY_FILES 处理",
          "LOCAL_PATH := $(call my-dir)", ""]
    for (p, r), v in sorted(elf.items()):
        base = os.path.basename(r)
        d = os.path.dirname(r)
        tgt = PART_VAR.get(p, "$(TARGET_OUT_VENDOR)")
        if v["type"] == "so":
            name = uniq(mod_name(lib_stem(base)), used, (p, r, v["bits"]))
            if d in ("lib", "lib64"):
                path = f"{tgt}/lib{v['bits']}"
            elif d.startswith("lib64/"):
                path = f"{tgt}/lib64/{d[6:]}"
            elif d.startswith("lib/"):
                path = f"{tgt}/lib/{d[4:]}"
            else:
                # 非标准位置（例如 etc/camera/aigc/libs）原样落回自己的目录
                path = f"{tgt}/{d}"
            cls = ["LOCAL_MODULE_CLASS := SHARED_LIBRARIES"]
        else:
            name = uniq(mod_name(base), used, (p, r, 64))
            path = f"{tgt}/{d}" if d else f"{tgt}/bin"
            cls = ["LOCAL_MODULE_CLASS := EXECUTABLES"]
        mods.append(name)
        mk += ["include $(CLEAR_VARS)",
               f"LOCAL_MODULE := {name}",
               f"LOCAL_MODULE_STEM := {base}",
               "LOCAL_MODULE_SUFFIX :=",
               f"LOCAL_SRC_FILES := proprietary/{p}/{r}",
               *cls,
               "LOCAL_MODULE_TAGS := optional",
               "LOCAL_CHECK_ELF_FILES := false",
               "LOCAL_STRIP_MODULE := false",
               f"LOCAL_MULTILIB := {v.get('bits', 64)}",
               f"LOCAL_MODULE_PATH := {path}",
               "include $(BUILD_PREBUILT)", ""]
    with open(os.path.join(out, "Android.mk"), "w") as f:
        f.write("\n".join(mk))

    # ---------------- <codename>-vendor.mk
    copies = []
    for (p, r), v in sorted(kind.items()):
        if v["type"] in ("so", "exe"):
            continue
        if v["type"] == "link" and v["broken"]:
            continue
        copies.append(f"    {tree_rel}/proprietary/{p}/{r}:{PART_VAR.get(p, '$(TARGET_OUT_VENDOR)')}/{r}")
    with open(os.path.join(out, f"{a.codename}-vendor.mk"), "w") as f:
        f.write(f"# 自动生成: tools/extract_blobs.py — OPPO {a.device_name} ({a.codename})\n")
        f.write(f"# 用法: $(call inherit-product, vendor/oppo/{a.codename}/{a.codename}-vendor.mk)\n\n")
        f.write(f"PRODUCT_SOONG_NAMESPACES += {tree_rel}\n\n")
        f.write("PRODUCT_PACKAGES += \\\n    " + " \\\n    ".join(mods) + "\n\n")
        f.write("PRODUCT_COPY_FILES += \\\n" + " \\\n".join(copies) + "\n")

    # ---------------- extract-files.sh
    sh = os.path.join(out, "extract-files.sh")
    with open(sh, "w") as f:
        f.write(f"""#!/bin/bash
# 从本地固件镜像重新提取全部 blob（无需 root，fsck.erofs 直接解 EROFS）
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
if [ $# -lt 1 ]; then
    echo "usage: $0 <directory containing vendor.img odm.img vendor_dlkm.img odm_dlkm.img>" >&2
    exit 1
fi
IMAGES="$1"
python3 "$HERE/tools/extract_blobs.py" --images-dir "$IMAGES" --out "$HERE" \\
    --codename {a.codename} --device-name {a.device_name} --refresh
""")
    os.chmod(sh, 0o755)

    # ---------------- tools/deref_links.py
    os.makedirs(os.path.join(out, "tools"), exist_ok=True)
    with open(os.path.join(out, "tools", "deref_links.py"), "w") as f:
        f.write('''#!/usr/bin/env python3
"""把 proprietary/ 里的符号链接替换成实体文件（给不支持 symlink 的集成方式用）。
注意：会额外占用约 0.8 GiB。"""
import os, sys, shutil
root = sys.argv[1] if len(sys.argv) > 1 else "proprietary"
n = 0
for dp, _, fs in os.walk(root):
    for fn in fs:
        p = os.path.join(dp, fn)
        if os.path.islink(p):
            t = os.path.realpath(p)
            if not os.path.exists(t):
                continue
            os.unlink(p)
            shutil.copy2(t, p)
            n += 1
print("dereferenced", n, "links")
''')
    shutil.copy2(os.path.abspath(__file__), os.path.join(out, "tools", "extract_blobs.py"))

    # ---------------- 报告
    with open(os.path.join(out, "BLOBS-REPORT.md"), "w") as f:
        f.write(f"# {a.device_name} ({a.codename}) — blob 提取报告\n\n")
        f.write(f"- 源镜像：`{a.images_dir}`\n- 分区：{', '.join(a.partitions)}\n")
        f.write(f"- 文件：{len(files)}（{total/2**30:.2f} GiB）\n")
        f.write(f"- ELF：{len(elf)}，其中被 bin/hw 依赖链引用 {len(seen)}\n")
        f.write(f"- 符号链接：{len(links)}（悬空 {n_broken}，未进 vendor.mk）\n\n")
        f.write("## 分区 / 目录明细\n\n| 分区 | 目录 | 文件 | 体积 |\n|---|---|---|---|\n")
        for (p, top), (n, sz) in sorted(stats.items()):
            f.write(f"| {p} | {top} | {n} | {sz/2**20:.1f} MiB |\n")
        f.write("\n## 未被 HAL 依赖链引用的 ELF（可裁剪候选）\n\n")
        f.write(f"共 {len([k for k in elf if k not in seen])} 个：\n\n")
        for p, r in sorted(k for k in elf if k not in seen)[:300]:
            f.write(f"- `{p}/{r}`\n")
        f.write("\n## 依赖未解析（应在 /system 或 /apex，属正常）\n\n")
        for need in sorted(missing):
            f.write(f"- `{need}` ← {', '.join(sorted(missing[need])[:3])}\n")
        if n_broken:
            f.write("\n## 悬空符号链接\n\n")
            for (p, r), v in sorted(links.items()):
                if v["broken"]:
                    f.write(f"- `{p}/{r}` → `{v['target']}`\n")
    print("[done]", out)


if __name__ == "__main__":
    main()
