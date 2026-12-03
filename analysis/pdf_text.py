"""The text of a PDF, laid out as on the page, by Poppler's `pdftotext -layout`.

The tables of three supplements are read from this text, and the reading depends on how the tool lays a page
out: another tool, or another version, can set the same table on other lines. So the tool is named, its
version is reported, and nothing here guesses.

- The tool is the program named by the environment variable PDFTOTEXT, or else `pdftotext` on the path.
- It must be Poppler's. Xpdf ships a program of the same name whose layout differs; it is refused.
- The working tables in `data/` were made with Poppler 26.09.0. The tests compare a new extraction with them
  and say which version they ran.

    python analysis/pdf_text.py FILE.pdf       print the text
    python analysis/pdf_text.py --tool         say which tool would be used

Standard library only; the tool itself is not part of this repository.
"""

import os
import re
import shutil
import subprocess
import sys

MADE_WITH = "26.09.0"


class NoTool(Exception):
    """No Poppler pdftotext is available on this machine."""


def version_of(banner):
    """The version named in what the tool says of itself, or raise NoTool when it is not Poppler's pdftotext."""
    version = re.search(r"pdftotext version (\S+)", banner)
    if "poppler" not in banner.lower() or not version:
        first = banner.strip().split("\n")[0] if banner.strip() else "nothing"
        raise NoTool("the pdftotext found is not Poppler's (it says: %s); set PDFTOTEXT to Poppler's" % first)
    return version.group(1)


def tool():
    """(path, version) of Poppler's pdftotext, or raise NoTool saying what was found."""
    path = os.environ.get("PDFTOTEXT") or shutil.which("pdftotext")
    if not path:
        raise NoTool("no pdftotext on the path, and PDFTOTEXT is not set")
    try:
        banner = subprocess.run([path, "-v"], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise NoTool("%s could not be run: %s" % (os.path.basename(path), e))
    return path, version_of(banner.stderr + banner.stdout)


def text(pdf_path):
    """The laid-out text of a PDF file, as lines joined by line ends."""
    path, _ = tool()
    done = subprocess.run([path, "-layout", pdf_path, "-"], capture_output=True, timeout=600, stdin=subprocess.DEVNULL)
    if done.returncode != 0:
        raise RuntimeError("pdftotext failed on %s: %s" % (os.path.basename(pdf_path),
                                                            done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout.decode("utf-8", "replace").replace("\r\n", "\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["--tool"]:
        try:
            print("Poppler pdftotext %s (the working tables were made with %s)" % (tool()[1], MADE_WITH))
        except NoTool as e:
            sys.exit(str(e))
    elif len(sys.argv) == 2:
        print(text(sys.argv[1]))
    else:
        sys.exit(__doc__)
