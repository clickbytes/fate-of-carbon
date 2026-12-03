"""The cells of an old binary Excel file (.xls, BIFF8 inside a compound file), read with the standard library.

Why it is here: the data of the lake paper (Reche and others 2025) are spreadsheets in this format. The
reader was written in the parent project (github.com/clickbytes/recurrent-abiogenesis, analysis/xls_cells.py
at its version 5.204) and is copied here unchanged below this paragraph. It is as short as the format
allows and reads values and nothing else: no formats, no dates, no formulas beyond their stored results.

What it does
  1. finds the stream named Workbook in the compound file (header, allocation table, directory);
  2. walks its records and keeps, sheet by sheet, the cells that hold a number or a text:
     NUMBER, RK, MULRK, LABELSST, LABEL, and the stored result of a FORMULA when it is a number;
  3. reads the shared strings, including a string that runs over into a continuation record.

What it does not do, each of which would make it wrong and is checked for or said
  * a workbook stream kept in the small-sector area (files under about 4 KB of workbook) stops it with a message;
  * an encrypted file stops it with a message;
  * dates are returned as the numbers Excel stores, cell formats are ignored.

    python analysis/xls_cells.py FILE.xls          print every sheet as tab-separated rows
    python analysis/xls_cells.py --self-test       constructed bytes, labelled as such
"""
import struct
import sys

SIGNATURE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
END, FREE = 0xFFFFFFFE, 0xFFFFFFFF


def workbook_stream(data):
    """The bytes of the stream named Workbook (or Book) in a compound file."""
    if data[:8] != SIGNATURE:
        raise SystemExit("not a compound file")
    shift = struct.unpack_from("<H", data, 30)[0]
    size = 1 << shift
    n_fat, first_dir = struct.unpack_from("<I", data, 44)[0], struct.unpack_from("<I", data, 48)[0]
    cutoff = struct.unpack_from("<I", data, 56)[0]
    first_difat, n_difat = struct.unpack_from("<II", data, 68)

    def sector(n):
        return data[(n + 1) * size:(n + 2) * size]
    difat = [x for x in struct.unpack_from("<109I", data, 76) if x not in (FREE, END)]
    nxt = first_difat
    for _ in range(n_difat):
        block = struct.unpack("<%dI" % (size // 4), sector(nxt))
        difat += [x for x in block[:-1] if x not in (FREE, END)]
        nxt = block[-1]
    fat = []
    for s in difat[:n_fat]:
        fat += struct.unpack("<%dI" % (size // 4), sector(s))

    def chain(start):
        out, n, seen = [], start, 0
        while n not in (END, FREE):
            out.append(sector(n))
            n = fat[n]
            seen += 1
            if seen > len(fat):
                raise SystemExit("the allocation table loops")
        return b"".join(out)
    directory = chain(first_dir)
    for i in range(0, len(directory), 128):
        entry = directory[i:i + 128]
        length = struct.unpack_from("<H", entry, 64)[0]
        name = entry[:max(0, length - 2)].decode("utf-16-le", "replace")
        if entry[66] == 2 and name in ("Workbook", "Book"):
            start = struct.unpack_from("<I", entry, 116)[0]
            stream_size = struct.unpack_from("<I", entry, 120)[0]
            if stream_size < cutoff:
                raise SystemExit("the workbook is kept in the small-sector area, which this reader does not read")
            return chain(start)[:stream_size]
    raise SystemExit("no stream named Workbook")


def records(stream):
    """[(identifier, bytes)] of a BIFF stream, as they stand."""
    out, pos = [], 0
    while pos + 4 <= len(stream):
        ident, length = struct.unpack_from("<HH", stream, pos)
        out.append((ident, stream[pos + 4:pos + 4 + length]))
        pos += 4 + length
    return out


def rk_value(rk):
    """The number an RK cell stores: thirty bits of an integer or of a float, with a flag for a hundredth."""
    if rk & 2:
        value = float(struct.unpack("<i", struct.pack("<I", rk))[0] >> 2)
    else:
        value = struct.unpack("<d", b"\x00\x00\x00\x00" + struct.pack("<I", rk & 0xFFFFFFFC))[0]
    return value / 100.0 if rk & 1 else value


def shared_strings(chunks):
    """The strings of an SST record and its continuations. `chunks` is the data of the SST record followed by
    the data of each CONTINUE record; a string broken at a boundary starts again with a byte saying whether
    its remaining letters are one byte or two."""
    total, unique = struct.unpack_from("<II", chunks[0], 0)
    out, c, pos = [], 0, 8

    def take(n):
        nonlocal c, pos
        got = b""
        while n > 0:
            if pos >= len(chunks[c]):
                c, pos = c + 1, 0
            piece = chunks[c][pos:pos + n]
            got += piece
            pos += len(piece)
            n -= len(piece)
        return got
    for _ in range(unique):
        if pos >= len(chunks[c]):
            c, pos = c + 1, 0
        count, flags = struct.unpack("<HB", take(3))
        runs = struct.unpack("<H", take(2))[0] if flags & 8 else 0
        extra = struct.unpack("<I", take(4))[0] if flags & 4 else 0
        wide, text, left = flags & 1, "", count
        while left > 0:
            if pos >= len(chunks[c]):
                c, pos = c + 1, 0
                wide = chunks[c][0] & 1
                pos = 1
            room = (len(chunks[c]) - pos) // (2 if wide else 1)
            n = min(left, room)
            raw = chunks[c][pos:pos + n * (2 if wide else 1)]
            text += raw.decode("utf-16-le" if wide else "latin-1", "replace")
            pos += len(raw)
            left -= n
        take(runs * 4)
        take(extra)
        out.append(text)
    return out


def sheets(data):
    """[(sheet name, {(row, column): value})] of an .xls file, in the order of the workbook."""
    stream = workbook_stream(data)
    recs = records(stream)
    if any(i == 0x002F for i, _ in recs):
        raise SystemExit("the file is encrypted")
    names, strings, k = [], [], 0
    while k < len(recs):
        ident, body = recs[k]
        if ident == 0x0085:
            n, flags = body[6], body[7]
            names.append(body[8:8 + n * (2 if flags & 1 else 1)].decode("utf-16-le" if flags & 1 else "latin-1", "replace"))
        elif ident == 0x00FC:
            chunks = [body]
            while k + 1 < len(recs) and recs[k + 1][0] == 0x003C:
                k += 1
                chunks.append(recs[k][1])
            strings = shared_strings(chunks)
        k += 1
    out, current, depth, seen_globals = [], None, 0, False
    for ident, body in recs:
        if ident == 0x0809:
            depth += 1
            if depth == 1:
                if not seen_globals:
                    seen_globals = True
                    current = None
                else:
                    current = {}
                    out.append(current)
        elif ident == 0x000A:
            depth -= 1
            if depth == 0:
                current = None
        elif current is not None and depth == 1:
            if ident == 0x0203:
                row, col = struct.unpack_from("<HH", body, 0)
                current[(row, col)] = struct.unpack_from("<d", body, 6)[0]
            elif ident == 0x027E:
                row, col = struct.unpack_from("<HH", body, 0)
                current[(row, col)] = rk_value(struct.unpack_from("<I", body, 6)[0])
            elif ident == 0x00BD:
                row, col = struct.unpack_from("<HH", body, 0)
                for j in range((len(body) - 6) // 6):
                    current[(row, col + j)] = rk_value(struct.unpack_from("<I", body, 4 + 6 * j + 2)[0])
            elif ident == 0x00FD:
                row, col = struct.unpack_from("<HH", body, 0)
                current[(row, col)] = strings[struct.unpack_from("<I", body, 6)[0]]
            elif ident == 0x0204:
                row, col = struct.unpack_from("<HH", body, 0)
                n, flags = struct.unpack_from("<HB", body, 6)
                current[(row, col)] = body[9:9 + n * (2 if flags & 1 else 1)].decode("utf-16-le" if flags & 1 else "latin-1", "replace")
            elif ident == 0x0006:
                row, col = struct.unpack_from("<HH", body, 0)
                if body[12:14] != b"\xff\xff":
                    current[(row, col)] = struct.unpack_from("<d", body, 6)[0]
    return list(zip(names + ["sheet %d" % (i + 1) for i in range(len(names), len(out))], out))


def rows_of(cells):
    """The cells of one sheet as a list of rows, empty cells as empty strings."""
    if not cells:
        return []
    height = max(r for r, _ in cells) + 1
    width = max(c for _, c in cells) + 1
    return [[cells.get((r, c), "") for c in range(width)] for r in range(height)]


def self_test():
    """Constructed bytes, not data."""
    one = struct.pack("<II", 2, 2) + struct.pack("<HB", 3, 0) + b"abc" + struct.pack("<HB", 2, 1) + "żó".encode("utf-16-le")
    broken = [struct.pack("<II", 1, 1) + struct.pack("<HB", 6, 0) + b"abc", b"\x00" + b"def"]
    widened = [struct.pack("<II", 1, 1) + struct.pack("<HB", 4, 0) + b"ab", b"\x01" + "cd".encode("utf-16-le")]
    stream = b"".join(struct.pack("<HH", i, len(b)) + b for i, b in ((0x0809, b"\x00" * 16), (0x000A, b"")))
    checks = [("an integer kept in thirty bits is read back, and one kept as hundredths is divided",
               rk_value((12345 << 2) | 2) == 12345.0 and rk_value((12345 << 2) | 3) == 123.45 and rk_value(((-7) << 2) & 0xFFFFFFFF | 2) == -7.0),
              ("a float kept in its upper thirty bits is read back", rk_value(struct.unpack("<I", struct.pack("<d", 1.5)[4:])[0]) == 1.5),
              ("two shared strings, one of one-byte letters and one of two-byte letters", shared_strings([one]) == ["abc", "żó"]),
              ("a string broken over two records is joined", shared_strings(broken) == ["abcdef"]),
              ("and one whose second part changes to two-byte letters is joined too", shared_strings(widened) == ["abcd"]),
              ("records are split at their stated lengths", [i for i, _ in records(stream)] == [0x0809, 0x000A]),
              ("a sheet's cells are laid out in rows with gaps left empty", rows_of({(0, 0): "a", (1, 2): 3.0}) == [["a", "", ""], ["", "", 3.0]])]
    for label, ok in checks:
        print("  %s  %s" % ("ok  " if ok else "FAIL", label))
    good = sum(1 for _, ok in checks if ok)
    print("Self-test: %d of %d constructed cases as expected." % (good, len(checks)))
    return 0 if good == len(checks) else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    for name, cells in sheets(open(sys.argv[1], "rb").read()):
        print("== %s: %d cells" % (name, len(cells)))
        for row in rows_of(cells):
            print("\t".join(("%g" % v) if isinstance(v, float) else str(v) for v in row))
