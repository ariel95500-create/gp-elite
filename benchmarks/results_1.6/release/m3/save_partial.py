"""The records of the cell k20_10T written so far, copied into this folder,
whole lines only and unread, so that a restart of the container loses at
most what was written since the last copy (as ../m2/save_partial.py does
for M2). With "restore", the records go back where run_cell_10T.sh writes
them, cut to whole lines: from that folder when it is still there, else
from the copy here. The bench resumes where its records stop.

    python save_partial.py            # copy: records folder -> here
    python save_partial.py restore    # back, whole lines
"""
import os
import sys

RECORDS = "/home/user/rel16_m3_records"
HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "var_k20_10T_1.6.0.jsonl"


def copy(src_dir, dst_dir):
    src = os.path.join(src_dir, NAME)
    if not os.path.exists(src):
        print("%s: no records in %s" % (NAME, src_dir))
        return
    with open(src, "rb") as fh:
        data = fh.read()
    whole = data[:data.rfind(b"\n") + 1]
    os.makedirs(dst_dir, exist_ok=True)
    with open(os.path.join(dst_dir, NAME), "wb") as fh:
        fh.write(whole)
    print("%s: %d lines, %s -> %s" % (NAME, whole.count(b"\n"), src_dir, dst_dir))


if __name__ == "__main__":
    if sys.argv[1:] == ["restore"]:
        if os.path.exists(os.path.join(RECORDS, NAME)):
            copy(RECORDS, HERE)
        copy(HERE, RECORDS)
    else:
        copy(RECORDS, HERE)
