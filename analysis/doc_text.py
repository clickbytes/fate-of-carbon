"""The text of an old binary Word file (.doc: a compound file with a WordDocument stream and a piece table).

Why it is here: the supplement of Wu and others 2016 is such a file, and its two tables are the only place
where the chemistry of the five waters is given. The reader decodes bytes and executes nothing.

    python analysis/doc_text.py FILE.doc           print the text; cells end with ' | ', paragraphs with a line end

What it does not do: formatting, footnotes kept outside the main text, pictures. An encrypted file stops it.

Standard library only.
"""

import struct
import sys

SIGNATURE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"


def streams(data):
    """Every stream of a compound file, by name."""
    if data[:8] != SIGNATURE:
        raise ValueError("not a compound file")
    shift, mini_shift = struct.unpack_from("<HH", data, 0x1E)
    size, mini_size = 1 << shift, 1 << mini_shift
    nfat, dir_start = struct.unpack_from("<II", data, 0x2C)
    cutoff, mini_start, _nmini, dif_start, ndif = struct.unpack_from("<IIIII", data, 0x38)

    def sector(n):
        off = (n + 1) * size
        return data[off:off + size]

    difat = list(struct.unpack_from("<109I", data, 0x4C))
    s = dif_start
    for _ in range(ndif):
        block = struct.unpack("<%dI" % (size // 4), sector(s))
        difat += block[:-1]
        s = block[-1]
    fat = []
    for n in difat[:nfat]:
        fat += struct.unpack("<%dI" % (size // 4), sector(n))

    def chain(start, table=fat, limit=10 ** 6):
        out, n, seen = [], start, 0
        while n < 0xFFFFFFFA and seen < limit:
            out.append(n)
            n = table[n]
            seen += 1
        return out

    directory = b"".join(sector(n) for n in chain(dir_start))
    entries = []
    for i in range(0, len(directory), 128):
        e = directory[i:i + 128]
        name_len = struct.unpack_from("<H", e, 0x40)[0]
        if not name_len:
            continue
        name = e[:max(0, name_len - 2)].decode("utf-16-le", "replace")
        start, length = struct.unpack_from("<II", e, 0x74)
        entries.append((name, e[0x42], start, length))
    root = [e for e in entries if e[1] == 5][0]
    mini = b"".join(sector(n) for n in chain(root[2]))[:root[3]]
    mini_fat = []
    for n in chain(mini_start):
        mini_fat += struct.unpack("<%dI" % (size // 4), sector(n))
    out = {}
    for name, kind, start, length in entries:
        if kind != 2:
            continue
        if length < cutoff:
            raw = b"".join(mini[n * mini_size:(n + 1) * mini_size] for n in chain(start, mini_fat))
        else:
            raw = b"".join(sector(n) for n in chain(start))
        out[name] = raw[:length]
    return out


def raw_text(data):
    """The characters of the main document, with Word's own marks for cells, paragraphs and pages."""
    st = streams(data)
    doc = st["WordDocument"]
    flags = struct.unpack_from("<H", doc, 0x0A)[0]
    if flags & 0x0100:
        raise ValueError("the file is encrypted")
    table = st["1Table" if flags & 0x0200 else "0Table"]
    fc, lcb = struct.unpack_from("<II", doc, 0x01A2)
    clx = table[fc:fc + lcb]
    i = 0
    while i < len(clx) and clx[i] == 1:
        i += 3 + struct.unpack_from("<H", clx, i + 1)[0]
    if clx[i] != 2:
        raise ValueError("no piece table")
    n = struct.unpack_from("<I", clx, i + 1)[0]
    plc = clx[i + 5:i + 5 + n]
    count = (n - 4) // 12
    cps = struct.unpack_from("<%dI" % (count + 1), plc, 0)
    parts = []
    for k in range(count):
        f = struct.unpack_from("<I", plc, 4 * (count + 1) + 8 * k + 2)[0]
        chars = cps[k + 1] - cps[k]
        if f & 0x40000000:
            off = (f & 0x3FFFFFFF) // 2
            parts.append(doc[off:off + chars].decode("cp1252", "replace"))
        else:
            parts.append(doc[f:f + 2 * chars].decode("utf-16-le", "replace"))
    return "".join(parts)


def text(data):
    """The text as lines: a cell mark becomes ' | ', a paragraph or line mark a line end, a page mark a line of its own."""
    shown = raw_text(data).replace("\x07", " | ").replace("\r", "\n").replace("\x0b", "\n").replace("\x0c", "\n--- page ---\n")
    return "".join(c if c in "\n\t" or ord(c) >= 32 else " " for c in shown)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    with open(sys.argv[1], "rb") as handle:
        print(text(handle.read()))
