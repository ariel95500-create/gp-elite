"""Review 2 of 1.6.0: is _KEEP_LIBRARIES, the name of the shared state that
C8 adds (state.py:57), passed on by the door gp_elite.core, as
docs/architecture.md:85-88 says of every name of the shared state?

    cd /tmp/review2 && /venv16r/bin/python -I core_door_keep_libraries.py
"""
import gp_elite.core as C
import gp_elite.state as S

print("names passed on by core (_STATE_NAMES):", len(C._STATE_NAMES),
      "; _KEEP_LIBRARIES among them:", "_KEEP_LIBRARIES" in C._STATE_NAMES)
try:
    print("read on gp_elite.core:", C._KEEP_LIBRARIES)
except AttributeError as e:
    print("read on gp_elite.core: AttributeError:", e)
C._KEEP_LIBRARIES = True
print("after gp_elite.core._KEEP_LIBRARIES = True, gp_elite.state._KEEP_LIBRARIES is", S._KEEP_LIBRARIES)
C._USE_LINEAR_SCALING = False
print("control, a name of 1.5: after gp_elite.core._USE_LINEAR_SCALING = False, state has", S._USE_LINEAR_SCALING)
