"""Review 1 of M5 (release 1.6.0): the numbers of the lines each page adds
since v1.5.1, English against French, as multisets, so that a figure in one
language and not in the other shows. Reads `git diff` only (read-only); the
French thousands separator (a space) and decimal comma are normalised.

    python3 -I en_fr_numbers.py > en_fr_numbers.txt     (from this folder)
"""
import re
import subprocess
from collections import Counter

ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                      cwd=__import__("os").path.dirname(__import__("os").path.abspath(__file__))).stdout.strip()
PAIRS = [("README.md", "README.fr.md"), ("LIMITATIONS.md", "LIMITATIONS.fr.md"),
         ("docs/features.md", "docs/fr/caracteristiques.md"), ("docs/units.md", "docs/fr/unites.md"),
         ("docs/usage.md", "docs/fr/utilisation.md"), ("docs/measurements.md", "docs/fr/mesures.md"),
         ("docs/architecture.md", "docs/fr/architecture.md")]


def added(path):
    d = subprocess.run(["git", "diff", "v1.5.1..HEAD", "--", path], capture_output=True, text=True,
                       cwd=ROOT).stdout
    lines = [l[1:] for l in d.splitlines() if l.startswith("+") and not l.startswith("+++")]
    return "\n".join(lines)


def numbers(text, fr):
    text = re.sub(r"\]\([^)]*\)", "]", text)            # links
    text = re.sub(r"`[^`]*`", " ", text)                  # code
    if fr:
        text = re.sub(r"(\d) (\d{3})\b", r"\1\2", text)   # 1 366 -> 1366
        text = re.sub(r"(\d),(\d)", r"\1.\2", text)       # 0,5 -> 0.5
    else:
        text = re.sub(r"(\d),(\d{3})\b", r"\1\2", text)   # 1,366 -> 1366
    text = text.replace("−", "-")
    return Counter(re.findall(r"-?\d+(?:\.\d+)?", text))


print("== the lines added since v1.5.1")
for en, fr in PAIRS:
    a, b = numbers(added(en), False), numbers(added(fr), True)
    print("%s / %s: %d and %d numbers; only in English %s; only in French %s" % (
        en, fr, sum(a.values()), sum(b.values()), dict(a - b), dict(b - a)))

print("\n== the whole pages at HEAD")
for en, fr in PAIRS:
    whole = lambda p: subprocess.run(["git", "show", "HEAD:" + p], capture_output=True, text=True,
                                     cwd=ROOT).stdout
    a, b = numbers(whole(en), False), numbers(whole(fr), True)
    print("%s / %s: %d and %d numbers; only in English %s; only in French %s" % (
        en, fr, sum(a.values()), sum(b.values()), dict(a - b), dict(b - a)))
