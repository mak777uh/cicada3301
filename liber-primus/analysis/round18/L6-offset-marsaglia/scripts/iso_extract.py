"""Extract the Marsaglia CDROM (ISO9660) with nothing but the standard library.

The lane's verifier shells out to `7z`, which is not installed on the host and cannot be installed without root. The ISO is a plain
ISO9660 image from 1995, so the whole of it can be read directly: the primary volume descriptor sits at sector 16, its root directory
record gives the first directory extent, and each directory is a run of records carrying name, extent and length. No extensions are
needed - the CDROM's own SHA-256 manifest is the authority on names and bytes, and `verify_marsaglia.py` checks every extracted file
against it afterwards.

This exists so the lane is not blocked by a packaging choice. It writes byte-identical files and nothing else; the hash gate downstream is
what decides whether the extraction is right.

    python3 iso_extract.py <iso> <outdir>
"""
import os
import sys

SECTOR = 2048


def read_sector(fh, lba, count=1):
    fh.seek(lba * SECTOR)
    return fh.read(SECTOR * count)


def record_at(buf, off):
    n = buf[off]
    if n == 0:
        return None
    ext = int.from_bytes(buf[off + 2:off + 6], "little")
    size = int.from_bytes(buf[off + 10:off + 14], "little")
    flags = buf[off + 25]
    namelen = buf[off + 32]
    name = buf[off + 33:off + 33 + namelen]
    return {"len": n, "extent": ext, "size": size, "flags": flags, "name": name}


def walk_dir(fh, lba, size):
    """yield (name, extent, size, is_dir) for every entry, skipping '.' and '..'"""
    data = read_sector(fh, lba, (size + SECTOR - 1) // SECTOR)
    off = 0
    out = []
    while off < len(data):
        rec = record_at(data, off)
        if rec is None:
            # records never straddle a sector boundary: jump to the next one
            nxt = (off // SECTOR + 1) * SECTOR
            if nxt <= off:
                break
            off = nxt
            continue
        name = rec["name"]
        if name not in (b"\x00", b"\x01"):
            out.append((name.decode("latin-1"), rec["extent"], rec["size"],
                        bool(rec["flags"] & 0x02)))
        off += rec["len"]
    return out


def extract(iso, outdir):
    written, total = [], 0
    with open(iso, "rb") as fh:
        pvd = None
        for lba in range(16, 32):
            sec = read_sector(fh, lba)
            if sec[1:6] != b"CD001":
                continue
            if sec[0] == 1:
                pvd = sec
                break
        if pvd is None:
            raise SystemExit("no ISO9660 primary volume descriptor found")
        root = record_at(pvd, 156)
        stack = [("", root["extent"], root["size"])]
        while stack:
            prefix, lba, size = stack.pop()
            for name, ext, sz, isdir in walk_dir(fh, lba, size):
                path = os.path.join(prefix, name) if prefix else name
                if isdir:
                    stack.append((path, ext, sz))
                    continue
                dest = os.path.join(outdir, path)
                os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
                fh.seek(ext * SECTOR)
                left = sz
                with open(dest, "wb") as out:
                    while left > 0:
                        chunk = fh.read(min(left, 1 << 22))
                        if not chunk:
                            break
                        out.write(chunk)
                        left -= len(chunk)
                written.append((path, sz))
                total += sz
    return written, total


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    iso, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    written, total = extract(iso, outdir)
    print("extracted %d files, %d bytes into %s" % (len(written), total, outdir))
    big = sorted(written, key=lambda x: -x[1])[:6]
    for name, size in big:
        print("  %-28s %10d" % (name, size))


if __name__ == "__main__":
    main()
