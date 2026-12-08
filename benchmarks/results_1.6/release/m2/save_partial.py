"""The records of M2 written so far, copied into this folder, so that a
restart of the container loses at most what was written since the last
copy. The container was restarted on 4 December 2026, between 06:36 and
11:05 UTC, and everything outside the repository was lost, M2 under way
included (../rebuild/rebuild.sh). Each bench resumes where its records stop
(a job done by one engine is run again by the other alone), so after
another restart the records copied here go back into the folder of the
records and the driver is started again.

    python save_partial.py            # copy: records folder -> here
    python save_partial.py restore    # copy back: here -> records folder

Only whole lines are copied: a line being written when the copy is made is
left for the next copy. No record is read: the script counts lines.
"""
import glob
import os
import shutil
import sys

RECORDS = "/home/user/rel16_m2_records"
HERE = os.path.dirname(os.path.abspath(__file__))


def copy(src_dir, dst_dir):
    os.makedirs(dst_dir, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(src_dir, "*.jsonl"))):
        if os.path.basename(path) == "table_columns.jsonl":
            continue                      # written at the end, from the data alone
        with open(path, "rb") as fh:
            data = fh.read()
        whole = data[:data.rfind(b"\n") + 1]
        with open(os.path.join(dst_dir, os.path.basename(path)), "wb") as fh:
            fh.write(whole)
        print("%s: %d lines" % (os.path.basename(path), whole.count(b"\n")))
    for path in sorted(glob.glob(os.path.join(src_dir, "machine_*.txt"))):
        shutil.copy(path, dst_dir)


if __name__ == "__main__":
    if sys.argv[1:] == ["restore"]:
        copy(HERE, RECORDS)
    else:
        copy(RECORDS, HERE)
