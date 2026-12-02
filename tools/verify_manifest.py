#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_manifest.py — kiểm tra bộ bàn giao KZL kDFU.

Kiểm tra:
  1. Đủ file (không thiếu payload nào) — danh sách bắt buộc.
  2. SHA-256 từng file, in ra manifest.
  3. exploit.js vẫn giữ nguyên license BSD của kudima
     (copyright + conditions + disclaimer).
  4. Các file .b64 decode được, kích thước sau decode đúng kỳ vọng.
  5. Host hardcode trong payload Mach-O (gốc hay đã patch).

Cách dùng:
    python3 tools/verify_manifest.py              # in manifest + kiểm tra
    python3 tools/verify_manifest.py --write      # cập nhật docs/MANIFEST.sha256
    python3 tools/verify_manifest.py --verify     # so với manifest đã lưu
"""

import argparse
import base64
import hashlib
import os
import re
import sys

REQUIRED = [
    ("index.html", 1000, False),
    ("css/webkit/universal.css", 500, False),
    ("KDFU/7/exploit.js", 9000, False),
    ("KDFU/7/loader.b64", 1000, True),
    ("KDFU/7/kdfu.b64", 90000, True),
    ("KDFU/7/tar.b64", 10, True),
    ("KDFU/7/kloader.b64", 10, True),
    ("KDFU/7/FirmwareBundles.tar.b64", 10, True),
    ("KDFU/8-9/exploit.js", 9000, False),
    ("KDFU/8-9/loader8.b64", 600, True),
    ("KDFU/8-9/loader9.b64", 700, True),
    ("KDFU/8-9/patch.b64", 500, True),
    ("KDFU/8-9/kdfu.b64", 120000, True),
    ("kdfu/tar", 1000000, False),
    ("kdfu/kloader", 50000, False),
    ("kdfu/FirmwareBundles.tar", 1500000, False),
    ("KZLVN_Root_CA.mobileconfig", 70000, False),
]

DECODED = {
    "KDFU/7/loader.b64": 948,
    "KDFU/7/kdfu.b64": 72768,
    "KDFU/8-9/loader8.b64": 484,
    "KDFU/8-9/loader9.b64": 544,
    "KDFU/8-9/patch.b64": 436,
    "KDFU/8-9/kdfu.b64": 96408,
}

# SHA-256 cua file goc tren jjr.one (da kiem chung 01/12/2026).
# Dich bang "tai lieu tham khao" chu khong phai "tai lieu cua KZL".
REFERENCE_SHA256 = {
    "KDFU/7/exploit.js": "bb6d7e119624e3e2a0e344e6a76913fc1bf4c09b28a8469dd291b52d73114e99",
    "KDFU/7/loader.b64": "9fe52d778d1d92e4c60692db34713bef6b0ceb6d3b2783ffe773640f4fa46df3",
    "KDFU/7/kdfu.b64": "7d4f4241aea4c35df6c4582c0e1c7d3db56b482b3b89fe25d529ebebf89606e7",
    "KDFU/7/tar.b64": "b996406eced6a52016d31c49257b358b40fc7572ac8f17def0c185a1af802be8",
    "KDFU/7/kloader.b64": "b996406eced6a52016d31c49257b358b40fc7572ac8f17def0c185a1af802be8",
    "KDFU/7/FirmwareBundles.tar.b64": "b996406eced6a52016d31c49257b358b40fc7572ac8f17def0c185a1af802be8",
    "KDFU/8-9/exploit.js": "6336cb39efee2a8e3c56f70e154c746d6573c1acd4eb26ef9f2f473f7df2fd63",
    "KDFU/8-9/loader8.b64": "4cb88a84e0eeb8ee987a67009654ca83ac0786af66e13af20c4c4035acd59015",
    "KDFU/8-9/loader9.b64": "16f603d349a4fc7e3a0c9793125087683e1e9a2a526c1810d46da5e26efaed8f",
    "KDFU/8-9/patch.b64": "fc192e2c5685b1a6b6fe4d5fa029367d98e0f874450a559f9707e4041e73d6c2",
    "KDFU/8-9/kdfu.b64": "518faa403c2acf9e8473a66c1ee3e8526a65ccca839d32d39ddfcb7e8d32ac72",
    "kdfu/tar": "de48b59b1eab22459610acc3d66916636a5aff4bb196b1193d5cedb5223cf743",
    "kdfu/kloader": "bec212b4d99a1e3b9fa4add663fa884a2435045d1e47051415f4e26e197f8132",
    "kdfu/FirmwareBundles.tar": "99e994df660748a15bbe4b24838e64c3f471acfaa87eba9e426d5dde2443a033",
}

LICENSE_MUST_CONTAIN = [
    "CVE-2018-4125 by WanderingGlitch",
    "Original exploit poc by kudima",
    "Exploit rewrite and expanded support by staturnz",
    "Copyright 2020, https://github.com/kudima",
    "Redistribution and use in source and binary forms",
    "THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS",
    "IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE",
]

HOST_RE = re.compile(rb"www[.]jjr[.]one")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=None)
    ap.add_argument("--write", action="store_true", help="ghi docs/MANIFEST.sha256")
    ap.add_argument("--verify", action="store_true", help="so với docs/MANIFEST.sha256")
    args = ap.parse_args()

    root = args.root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    errors = []
    lines = []

    print("=" * 72)
    print("KZL kDFU - kiem tra bo bang giao")
    print("thu muc: %s" % root)
    print("=" * 72)

    print("")
    print("[1] File bat buoc")
    for rel, minsize, is_b64 in REQUIRED:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            errors.append("THIEU FILE: %s" % rel)
            print("   MISSING  %s" % rel)
            continue
        size = os.path.getsize(path)
        digest = sha256_file(path)
        if size < minsize:
            errors.append("SIZE nho hon ky vong: %s (%d < %d)" % (rel, size, minsize))
        lines.append("%s  %10d  %s" % (digest, size, rel))
        print("   OK       %-34s %9d byte  %s" % (rel, size, digest[:16] + "..."))

    print("")
    print("[2] Giay phep BSD cua kudima (chi file exploit iOS 7 - nguyen ban co header)")
    path = os.path.join(root, "KDFU/7/exploit.js")
    if os.path.isfile(path):
        txt = open(path, "rb").read()
        missing = [m for m in LICENSE_MUST_CONTAIN if m.encode() not in txt]
        if missing:
            errors.append("thieu noi dung license trong KDFU/7/exploit.js: %s" % missing)
            print("   FAIL     KDFU/7/exploit.js - thieu: %s" % ", ".join(missing))
        else:
            print("   OK       KDFU/7/exploit.js - du copyright + conditions + disclaimer")
    print("   (LUU Y: KDFU/8-9/exploit.js ban goc KHONG co header license - giu nguyen nguyen ban)")

    print("")
    print("[2b] Byte-identical voi ban goc tren jjr.one")
    for rel, ref in sorted(REFERENCE_SHA256.items()):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        got = sha256_file(path)
        if got == ref:
            print("   OK       %-34s khop byte-for-byte" % rel)
        elif os.path.exists(path + ".orig"):
            print("   PATCHED  %-34s da patch host (co file .orig) - khong phai loi" % rel)
        else:
            errors.append("khac ban goc: %s (%s != %s)" % (rel, got[:16], ref[:16]))
            print("   DIFF     %-34s %s != %s" % (rel, got[:16], ref[:16]))

    print("")
    print("[3] File .b64 decode duoc")
    for rel, expected in DECODED.items():
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        raw = open(path, "rb").read()
        try:
            dec = base64.b64decode(raw)
        except Exception as e:
            errors.append("base64 hong: %s (%s)" % (rel, e))
            print("   FAIL     %s - %s" % (rel, e))
            continue
        if len(dec) != expected:
            errors.append("kich thuoc decode sai: %s (%d != %d)" % (rel, len(dec), expected))
            print("   FAIL     %s - decode %d byte, can %d" % (rel, len(dec), expected))
        else:
            print("   OK       %-34s decode %7d byte" % (rel, len(dec)))

    print("")
    print("[4] Host hardcode trong payload Mach-O")
    for rel in ("KDFU/7/kdfu.b64", "KDFU/8-9/kdfu.b64"):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        dec = base64.b64decode(open(path, "rb").read())
        m = HOST_RE.search(dec)
        state = "GOC upstream (www.jjr.one)" if m else "da patch sang host khac"
        print("   %-24s %s" % (rel, state))

    print("")
    print("[5] Manifest")
    manifest_path = os.path.join(root, "docs", "MANIFEST.sha256")
    manifest_txt = "\n".join(sorted(lines)) + "\n"
    if args.write:
        with open(manifest_path, "w") as f:
            f.write(manifest_txt)
        print("   da ghi %s (%d file)" % (os.path.relpath(manifest_path, root), len(lines)))
    if args.verify and os.path.isfile(manifest_path):
        saved = open(manifest_path).read().strip().split("\n")
        if saved == sorted(lines):
            print("   khop voi docs/MANIFEST.sha256 - OK")
        else:
            errors.append("manifest lech so voi docs/MANIFEST.sha256")
            print("   LECH so voi docs/MANIFEST.sha256")
    for l in sorted(lines):
        print("   %s" % l)

    print("")
    print("=" * 72)
    if errors:
        print("KET QUA: %d loi" % len(errors))
        for e in errors:
            print("  - %s" % e)
        return 1
    print("KET QUA: TAT CA OK - %d file, khong thieu payload nao." % len(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
