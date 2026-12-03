"""The inputs that are not committed: where each one is, and that it is the file the manifest names.

Every script that reads such an input asks for it here, so the size and the SHA-256 are compared in one place.
An input that is absent is named and never worked around; an input that changed upstream is a different input.

    python analysis/inputs.py            say, for every row of data/inputs.tsv, whether the file is here and is the same

Standard library only.
"""

import hashlib
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "data", "inputs.tsv")
FIELDS = ["path", "source", "version_or_access_date", "bytes", "sha256"]


class Missing(Exception):
    """The input is not on this machine. Fetch it with `python analysis/fetch_inputs.py`."""


class Changed(Exception):
    """The file on this machine is not the file the manifest names."""


def manifest(path=MANIFEST):
    """The rows of the manifest as dicts, in the order written."""
    rows = []
    with io.open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\r\n")
            if not line.strip() or line.startswith("#"):
                continue
            cells = line.split("\t")
            if len(cells) != len(FIELDS):
                raise ValueError("%s line %d: %d cells, and a row has %d (%s)"
                                 % (os.path.basename(path), n, len(cells), len(FIELDS), ", ".join(FIELDS)))
            row = dict(zip(FIELDS, cells))
            row["bytes"] = int(row["bytes"])
            rows.append(row)
    return rows


def row(rel):
    for r in manifest():
        if r["path"] == rel:
            return r
    raise KeyError("%s is not a row of data/inputs.tsv" % rel)


def have(rel):
    return os.path.isfile(os.path.join(ROOT, rel))


def verify(data, r):
    """Raise Changed unless the bytes are the ones the row names."""
    digest = hashlib.sha256(data).hexdigest()
    if len(data) != r["bytes"] or digest != r["sha256"]:
        raise Changed("%s: %d bytes, sha256 %s; the manifest names %d bytes, sha256 %s"
                      % (r["path"], len(data), digest, r["bytes"], r["sha256"]))
    return data


def read(rel):
    """The bytes of an input, after its size and checksum were compared with the manifest."""
    r = row(rel)
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        raise Missing("%s is not here; run `python analysis/fetch_inputs.py` (source: %s)" % (rel, r["source"]))
    with open(p, "rb") as f:
        return verify(f.read(), r)


def main():
    code = 0
    for r in manifest():
        try:
            read(r["path"])
            print("same     %s" % r["path"])
        except Missing:
            print("absent   %s" % r["path"])
        except Changed as e:
            print("CHANGED  %s" % e)
            code = 1
    return code


if __name__ == "__main__":
    sys.exit(main())
