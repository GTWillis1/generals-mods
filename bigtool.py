#!/usr/bin/env python3
"""Minimal reader/writer for C&C Generals .big archives (BIGF / BIG4).

Usage:
  bigtool.py list  ARCHIVE [filter]
  bigtool.py cat   ARCHIVE INTERNAL_PATH
  bigtool.py extract ARCHIVE OUTDIR [filter]
  bigtool.py pack  SRCDIR ARCHIVE      (writes BIGF, paths use backslashes)
"""
import os
import struct
import sys


def read_index(path):
    with open(path, "rb") as f:
        magic = f.read(4)
        if magic not in (b"BIGF", b"BIG4"):
            raise SystemExit(f"{path}: not a BIG archive (magic={magic!r})")
        _size = struct.unpack("<I", f.read(4))[0]
        count, _hdr = struct.unpack(">II", f.read(8))
        entries = []
        for _ in range(count):
            off, sz = struct.unpack(">II", f.read(8))
            name = bytearray()
            while True:
                c = f.read(1)
                if c in (b"\0", b""):
                    break
                name += c
            entries.append((name.decode("latin-1"), off, sz))
        return magic, entries


def cmd_list(path, flt=None):
    magic, entries = read_index(path)
    for name, off, sz in entries:
        if flt and flt.lower() not in name.lower():
            continue
        print(f"{sz:>10}  {name}")
    print(f"# {magic.decode()} {len(entries)} entries", file=sys.stderr)


def cmd_cat(path, want):
    _, entries = read_index(path)
    want_n = want.replace("/", "\\").lower()
    with open(path, "rb") as f:
        for name, off, sz in entries:
            if name.lower() == want_n:
                f.seek(off)
                sys.stdout.buffer.write(f.read(sz))
                return
    raise SystemExit(f"not found: {want}")


def cmd_extract(path, outdir, flt=None):
    _, entries = read_index(path)
    with open(path, "rb") as f:
        for name, off, sz in entries:
            if flt and flt.lower() not in name.lower():
                continue
            rel = name.replace("\\", "/")
            dest = os.path.normpath(os.path.join(outdir, rel))
            if not dest.startswith(os.path.normpath(outdir) + os.sep):
                continue  # refuse path traversal
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            f.seek(off)
            with open(dest, "wb") as o:
                o.write(f.read(sz))


def cmd_pack(srcdir, archive):
    files = []
    for root, _dirs, names in os.walk(srcdir):
        for n in sorted(names):
            if n.startswith("."):
                continue
            full = os.path.join(root, n)
            rel = os.path.relpath(full, srcdir).replace("/", "\\")
            files.append((rel, full))
    files.sort()
    hdr = 16 + sum(8 + len(r.encode("latin-1")) + 1 for r, _ in files)
    # Original archives pad the header with an 8-byte "L253" marker block
    data_start = hdr + 8
    entries, off = [], data_start
    for rel, full in files:
        sz = os.path.getsize(full)
        entries.append((rel, off, sz, full))
        off += sz
    with open(archive, "wb") as o:
        o.write(b"BIGF")
        o.write(struct.pack("<I", off))
        o.write(struct.pack(">II", len(entries), data_start))
        for rel, eoff, sz, _ in entries:
            o.write(struct.pack(">II", eoff, sz))
            o.write(rel.encode("latin-1") + b"\0")
        o.write(b"L253\0\0\0\0")
        for _, _, _, full in entries:
            with open(full, "rb") as fin:
                o.write(fin.read())
    print(f"wrote {archive}: {len(entries)} files, {off} bytes")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    cmd = a[0]
    if cmd == "list":
        cmd_list(a[1], a[2] if len(a) > 2 else None)
    elif cmd == "cat":
        cmd_cat(a[1], a[2])
    elif cmd == "extract":
        cmd_extract(a[1], a[2], a[3] if len(a) > 3 else None)
    elif cmd == "pack":
        cmd_pack(a[1], a[2])
    else:
        raise SystemExit(__doc__)
