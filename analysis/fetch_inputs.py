"""Fetch the inputs that are not committed into `external/`, which git ignores, and keep only what matches.

    python analysis/fetch_inputs.py            fetch every row of data/inputs.tsv that is absent, then verify all
    python analysis/fetch_inputs.py --check    verify what is here and fetch nothing

Each row names an address, a size and a SHA-256. A file is written only if its bytes are the ones named; a
file that differs is refused and reported, because a file that changed upstream is a different input and the
tables made from the old one no longer follow from it.

What is sent: the address and a generic client name, and nothing else. The files are third-party material and
are treated as data: they are stored each under its own folder of `external/`, away from every script.

Standard library only.
"""

import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inputs  # noqa: E402

CLIENT = {"User-Agent": "python-urllib"}


def fetch(r):
    request = urllib.request.Request(r["source"], headers=CLIENT)
    with urllib.request.urlopen(request, timeout=180) as response:
        return response.read()


def main(argv):
    check_only = "--check" in argv
    code = 0
    for r in inputs.manifest():
        target = os.path.join(inputs.ROOT, r["path"])
        if not os.path.isfile(target):
            if check_only:
                print("absent   %s" % r["path"])
                continue
            try:
                data = inputs.verify(fetch(r), r)
            except (urllib.error.URLError, OSError) as e:
                print("FAILED   %s: %s (%s)" % (r["path"], e, r["source"]))
                code = 1
                continue
            except inputs.Changed as e:
                print("REFUSED  %s" % e)
                code = 1
                continue
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as f:
                f.write(data)
            print("fetched  %s (%d bytes)" % (r["path"], len(data)))
            continue
        try:
            inputs.read(r["path"])
            print("same     %s" % r["path"])
        except inputs.Changed as e:
            print("CHANGED  %s" % e)
            code = 1
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
