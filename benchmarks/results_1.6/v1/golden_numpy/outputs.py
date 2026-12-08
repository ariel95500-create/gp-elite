"""The outputs of the four seed finders on the three small tables of
tests/test_v1_columns.py (its _small_tables and _outputs, numbers as
float.hex), for the gp_elite found on sys.path; one JSON line.

    python -I outputs.py <tests folder> <engine label> <setting label>
"""
import json
import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
from gp_elite import seeds  # noqa: E402
import test_v1_columns as T  # noqa: E402

print(json.dumps(dict(numpy=np.__version__, engine=sys.argv[2], setting=sys.argv[3],
                      engine_file=seeds.__file__,
                      out={n: T._outputs(X, y) for n, X, y in T._small_tables()})))
