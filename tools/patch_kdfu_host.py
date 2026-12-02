#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patch_kdfu_host.py — doi host ma payload Mach-O dung de tai 3 file runtime.

BOI CANH
---------
Trong KDFU/7/kdfu.b64 va KDFU/8-9/kdfu.b64 co hai binary Mach-O 32-bit ARM
(dang base64 mot dong, khong xuong dong). Khi chay tren may, cac binary nay
tu tai ve qua HTTP 3 file runtime:

    <HOST>/kdfu/tar
    <HOST>/kdfu/kloader
    <HOST>/kdfu/FirmwareBundles.tar

HOST bi hardcode dang chuoi C "www.jjr.one" trong __cstring. Chuoi nay nam
ngay canh truoc chuoi "/kdfu/tar", nen KHONG the ghi de bang chuoi dai hon ma
khong lam hong duong dan ke ben.

GIOI HAN
--------
    len(host moi) <= 11 ky tu  (chieu dai "www.jjr.one")

Thuc te: hay tao mot alias NGAN cho host that, vi du:
    k.kzl.io   ->  CNAME  ->  kzl-kdfu.pages.dev
roi chay:
    python3 tools/patch_kdfu_host.py k.kzl.io

CACH DUNG
---------
    python3 tools/patch_kdfu_host.py --check
    python3 tools/patch_kdfu_host.py <host>          # ghi de (tu backup .orig)
    python3 tools/patch_kdfu_host.py <host> --dry-run
    python3 tools/patch_kdfu_host.py --restore        # tra ve ban goc

CHI SUA DUNG MOT DAY BYTE trong moi file: chuoi host + byte NUL ket thuc.
Moi byte khac giu nguyen 100%.
"""

import argparse
import base64
import hashlib
import os
import shutil
import sys

HOST_OLD = b"www.jjr.one"
MARKER = b"/kdfu/"
TARGETS = [
    os.path.join("KDFU", "7", "kdfu.b64"),
    os.path.join("KDFU", "8-9", "kdfu.b64"),
]
MAX_LEN = len(HOST_OLD)  # 11


def die(msg, code=1):
    sys.stderr.write("ERROR: %s\n" % msg)
    sys.exit(code)


def read_payload(path):
    if not os.path.isfile(path):
        die("khong tim thay %s" % path)
    raw = open(path, "rb").read()
    try:
        dec = base64.b64decode(raw)
    except Exception as e:
        die("base64 hong trong %s: %s" % (path, e))
    return dec, raw


def locate_slot(dec):
    """Tim chuoi host trong binary.

    Chuoi host luon nam ngay TRUOC chuoi "/kdfu/..." (duong dan tai file
    runtime), nen ta danh dau bang chuoi "/kdfu/" roi lui ve qua byte NUL
    va chuoi host. Cach nay doc duoc ca khi file da duoc patch sang host khac.

    Tra ve (offset, length, host_bytes) hoac (None, None, None).
    """
    m = dec.find(MARKER)
    if m < 0 or m == 0 or dec[m - 1:m] != b"\x00":
        return None, None, None
    # bo qua run byte NUL o cuoi (do padding sau khi patch)
    p = m - 1
    while p > 0 and dec[p - 1:p] == b"\x00":
        p -= 1
    # chuoi host ket thuc tai p (khong tinh), lui ve dau chuoi
    start = p
    while start > 0 and dec[start - 1:start] != b"\x00":
        start -= 1
    host = dec[start:p]
    if not host or len(host) > 64:
        return None, None, None
    # slot = [start, m) : chuoi host + byte NUL dem vao
    return start, m - start, host


def patch_binary(dec, new_host):
    """Ghi host moi de len chuoi host cu, giu nguyen chieu dai slot."""
    off, ln, host_b = locate_slot(dec)
    if off is None:
        return None
    if len(new_host) + 1 > ln:
        return None
    out = bytearray(dec)
    out[off:off + ln] = new_host + b"\x00" * (ln - len(new_host))
    return bytes(out)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def cmd_check(root):
    print("Host hien tai trong payload:")
    for rel in TARGETS:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            print("  %-24s <thieu file>" % rel)
            continue
        dec, raw = read_payload(path)
        off, ln, host_b = locate_slot(dec)
        host = host_b.decode("ascii", "replace") if host_b is not None else "<khong tim thay>"
        if host == HOST_OLD.decode():
            state = "GOC (upstream)"
        elif host_b is not None:
            state = "DA PATCH"
        else:
            state = "?"
        print("  %-24s host=%-16s [%s]  sha256=%s" % (rel, host, state, sha256_file(path)))
    return 0


def cmd_patch(root, host, dry_run=False):
    if len(host.encode("utf-8")) > MAX_LEN:
        die("host '%s' dai %d ky tu > %d. Hay dung alias ngan (vd: k.kzl.io)"
            % (host, len(host.encode("utf-8")), MAX_LEN))
    if "/" in host or ":" in host or " " in host:
        die("host khong duoc chua '/', ':' hoac khoang trang")
    new_host = host.encode("ascii", "replace")
    print("Se patch host: %s -> %s" % (HOST_OLD.decode(), host))
    for rel in TARGETS:
        path = os.path.join(root, rel)
        dec, raw = read_payload(path)
        off, ln, host_b = locate_slot(dec)
        if off is None:
            print("  %-24s bo qua (khong tim thay chuoi host)" % rel)
            continue
        cur_host = host_b.decode("ascii", "replace")
        if cur_host != HOST_OLD.decode() and cur_host != host:
            die("%s dang dung host '%s'. Hay chay --restore truoc khi patch lai." % (rel, cur_host))
        if len(new_host) + 1 > ln:
            die("host moi dai hon slot (%d > %d) trong %s" % (len(new_host), ln, rel))
        new_dec = patch_binary(dec, new_host)
        if new_dec is None:
            die("patch that bai cho %s" % rel)
        diff = [i for i in range(len(dec)) if dec[i] != new_dec[i]]
        allowed = set(range(off, off + ln))
        if not set(diff).issubset(allowed):
            die("kiem tra thay doi byte that bai cho %s" % rel)
        if new_dec.find(MARKER) != dec.find(MARKER):
            die("duong dan /kdfu/ bi thay doi - huy")
        if dry_run:
            print("  %-24s DRY-RUN: se ghi %d byte base64 (hien %d)" % (rel, len(base64.b64encode(new_dec)), len(raw)))
            continue
        bak = path + ".orig"
        if not os.path.exists(bak):
            shutil.copy2(path, bak)
            print("  %-24s backup -> %s" % (rel, os.path.basename(bak)))
        open(path, "wb").write(base64.b64encode(new_dec))
        print("  %-24s OK  sha256=%s" % (rel, sha256_file(path)))
    if not dry_run:
        print("")
        print("Xong. Nho phuc vu du 3 file runtime tai <HOST>/kdfu/ :")
        print("  kdfu/tar, kdfu/kloader, kdfu/FirmwareBundles.tar")
    return 0


def cmd_restore(root):
    for rel in TARGETS:
        path = os.path.join(root, rel)
        bak = path + ".orig"
        if os.path.exists(bak):
            shutil.copy2(bak, path)
            os.remove(bak)
            print("  %-24s da khoi phuc ban goc" % rel)
        else:
            print("  %-24s khong co file .orig (khong can khoi phuc)" % rel)
    return 0


def main():
    ap = argparse.ArgumentParser(description="Doi host tai file runtime trong payload kDFU")
    ap.add_argument("host", nargs="?", help="host moi (toi da %d ky tu)" % MAX_LEN)
    ap.add_argument("--root", default=None, help="thu muc goc cua trang (mac dinh: thu muc cha cua tools/)")
    ap.add_argument("--check", action="store_true", help="chi hien thi host hien tai")
    ap.add_argument("--restore", action="store_true", help="khoi phuc ban goc tu file .orig")
    ap.add_argument("--dry-run", action="store_true", help="khong ghi file")
    args = ap.parse_args()

    root = args.root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    if args.restore:
        return cmd_restore(root)
    if args.check or not args.host:
        return cmd_check(root)
    return cmd_patch(root, args.host, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
