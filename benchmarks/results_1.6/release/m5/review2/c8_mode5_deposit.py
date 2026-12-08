"""Review 2 of 1.6.0: what evolve keeps, at its start, of what mode 5 of the
console gives it. Mode 5 imports grammar_shared_base.json when the file is in
the folder (C12), then deposits its seed expression in the library of
fragments ([v17-SEED], console.py), then calls evolve. C8 keeps the three
memories once after an import (state._KEEP_LIBRARIES), and empties them
otherwise.

The console runs for real (N_MAX 100, ultrafast), in an empty folder, with or
without a grammar file; search.init_probe_set, the first call of evolve after
its decision to keep or to empty the memories, is replaced by a stand-in that
records the three memories and stops the run there.

    cd /tmp/review2/<empty folder> && /venv16r/bin/python -I c8_mode5_deposit.py {no_file|file}
"""
import builtins
import json
import sys

from gp_elite import console, search, state
from gp_elite.tree import to_string

SEED_CONSTANTS = ("0.251139", "2.416812", "1.203302", "3.902016")   # of [v17-SEED]

case = sys.argv[1]
if case == "file":
    with open("grammar_shared_base.json", "w") as fh:
        json.dump({"version": "16.0", "n_transitions": 1,
                   "transitions": {"*::+::left": {"X[0]": 3.0, "*": 1.0}}}, fh)

answers = iter(["5", "100", "u", ""])
builtins.input = lambda *a, **k: next(answers, "")


class Stop(Exception):
    pass


seen = {}


def stand_in(cfg, n_probe=30):
    seen.update(
        fragments=len(state.FRAGMENT_LIB.fragments),
        fragments_of_the_seed_expression=sum(
            any(c in to_string(e.node) for c in SEED_CONSTANTS)
            for e in state.FRAGMENT_LIB.fragments.values()),
        transitions=len(state.SEQ_MEM.transitions),
        keep_flag_after=state._KEEP_LIBRARIES)
    raise Stop


search.init_probe_set = stand_in
try:
    console._interactive_menu()
except Stop:
    pass
print(json.dumps(dict(case=case, **seen)))
