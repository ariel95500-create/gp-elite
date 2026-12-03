"""M5 review 1: the lines this branch added to each English page and to its
French page (git diff 1771664..00f6209), with the code spans and the numbers
of each side, to compare them figure by figure. Read-only.
    PYTHONDONTWRITEBYTECODE=1 python3 en_fr.py > en_fr.txt
"""
import re
import subprocess

REPO = "/home/user/gp-elite"
PAIRS = [("docs/usage.md", "docs/fr/utilisation.md"),
         ("docs/units.md", "docs/fr/unites.md"),
         ("docs/features.md", "docs/fr/caracteristiques.md")]


def added(path):
    d = subprocess.run(["git", "-C", REPO, "diff", "1771664", "00f6209", "--", path],
                       capture_output=True, text=True).stdout
    return " ".join(l[1:].strip() for l in d.splitlines()
                    if l.startswith("+") and not l.startswith("+++"))


for en, fr in PAIRS:
    a, b = added(en), added(fr)
    ca, cb = re.findall(r"`([^`]+)`", a), re.findall(r"`([^`]+)`", b)
    na = re.findall(r"\d+(?:\.\d+)*", re.sub(r"`[^`]+`", "", a))
    nb = re.findall(r"\d+(?:\.\d+)*", re.sub(r"`[^`]+`", "", b))
    print("== %s | %s" % (en, fr))
    print("   EN: %s" % a)
    print("   FR: %s" % b)
    print("   code spans equal: %s (%d)" % (ca == cb, len(ca)))
    if ca != cb:
        print("      EN %s\n      FR %s" % (ca, cb))
    print("   numbers outside code spans equal: %s  EN %s  FR %s" % (na == nb, na, nb))
