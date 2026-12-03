"""After M5, review 2, finding 4: the mutants of review 2 (../review2/s02_mutants.py), each a wrong
or partial version of one correction, made again on the corrected code, with a few more for the
cases the round adds, and run against the tests of the same commit (both files of the
corrections). "caught": at least one test fails; "NOT caught": they all pass on a wrong correction.

    python mutants_again.py <commit>
"""
import os
import shutil
import subprocess
import sys

REPO = "/home/user/gp-elite"
W = "/tmp/m5_mutants_again"

# (name, what, module, [(old, new)], -k expression of the tests to run)
MUTANTS = [
    ("c1_zero", "correction 1 reports 0 for every constant model",
     "api.py", [("mse_tr = _m_tr\n", "mse_tr = 0.0\n")], "test_1"),
    ("c1_all_rows", "correction 1 computes the MSE on all the rows, hold-out included",
     "api.py", [("core.evaluate_vector(best, np.asarray(tr_xs, dtype=float))",
                 "core.evaluate_vector(best, np.asarray(X_full, dtype=float))"),
                ("np.asarray(tr_ys, dtype=float)) ** 2", "np.asarray(y_full, dtype=float)) ** 2")], "test_1"),
    ("c2_restore_on_exception_only", "correction 2 puts the generators back only when the fit raises",
     "api.py", [("    finally:\n        random.setstate(_callers_python_state)\n"
                 "        np.random.set_state(_callers_numpy_state)\n",
                 "    except BaseException:\n        random.setstate(_callers_python_state)\n"
                 "        np.random.set_state(_callers_numpy_state)\n        raise\n")], "test_2"),
    ("c2_numpy_only", "correction 2 puts back numpy.random only",
     "api.py", [("        random.setstate(_callers_python_state)\n", "")], "test_2"),
    ("c2_python_only", "correction 2 puts back random only",
     "api.py", [("        np.random.set_state(_callers_numpy_state)\n", "")], "test_2"),
    ("c3_upper_only", "correction 3 checks only the upper bound",
     "api.py", [("or not 0 <= int(extrapolate_feature) < len(feature_names)):",
                 "or int(extrapolate_feature) >= len(feature_names)):")], "test_3"),
    ("c3_bool_taken", "correction 3 takes a bool as an index",
     "api.py", [("if (isinstance(extrapolate_feature, bool)\n                        or not isinstance",
                 "if (False\n                        or not isinstance")], "test_3"),
    ("c4_no_stray_paren", "correction 4 without the refusal of a stray ')'",
     "dim_search.py", [('        if t == ")":\n            raise ValueError("unite invalide %r : parenthese inattendue" % s)\n', "")], "test_4"),
    ("c4_no_group_exponent", "correction 4 without the exponent of a group",
     "dim_search.py", [("                pos[0] += 1\n            return exponent(d)\n",
                        "                pos[0] += 1\n            return d\n")], "test_4"),
    ("c4_operator_taken", "correction 4 reads an operator where a unit is expected as a unit",
     "dim_search.py", [("        if t is not None and kind(t) == \"op\":\n", "        if False:\n")], "test_4"),
    ("c5_negative_index_kept", "correction 5 without the refusal of a negative index",
     "dimensions.py", [("    if i < 0 or (names is not None and i >= len(names)):\n",
                        "    if (names is not None and i >= len(names)):\n")], "test_5"),
    ("c5_no_upper_bound", "correction 5 without the refusal of an index past the last column",
     "dimensions.py", [("    if i < 0 or (names is not None and i >= len(names)):\n", "    if i < 0:\n")], "test_5"),
    ("c5_names_reversed", "correction 5 maps a name to the wrong column (reversed order)",
     "dimensions.py", [("            return names.index(ks)\n", "            return len(names) - 1 - names.index(ks)\n")], "test_5"),
    ("c5_Xi_first_digit_only", "correction 5 reads only the first digit of 'Xi' (X12 -> column 1)",
     "dimensions.py", [("            i = int(ks[1:])\n", "            i = int(ks[1])\n")], "test_5"),
    ("c5_audit_without_names", "correction 5: audit_pareto does not pass the names of the result",
     "dimensions.py", [('    names = getattr(result, "feature_names", None)\n', "    names = None\n")], "test_5"),
    ("c5_every_value_parsed", "correction 5 parses every unit value that is not a dict, as the first candidate",
     "dimensions.py", [("    if isinstance(v, str):\n        from .dim_search import parse_unit_string\n",
                        "    if not isinstance(v, dict):\n        from .dim_search import parse_unit_string\n")], "test_5"),
    ("c7_last_error", "correction 7 keeps the last exception, not the first",
     "stability.py", [("            if first_error is None:\n                first_error = ", "            if True:\n                first_error = ")], "test_7"),
    ("c7_no_reason_printed", "correction 7 prints no reason when verbose",
     "stability.py", [('                print("Stability: all runs failed. The first: %s" % first_error)\n',
                       '                print("Stability: all runs failed.")\n')], "test_7"),
    ("c7_error_when_no_run", "correction 7 says that every run failed when none was asked",
     "stability.py", [("        if first_error is not None:\n            out[\"error\"] = first_error\n",
                       "        if True:\n            out[\"error\"] = first_error\n")], "test_7"),
    ("c9_broken_after_the_fit", "correction 9, option 7 raises once the fit has returned",
     "console.py", [('        print(f"  Done in {time.time()-_t7:.0f}s")\n',
                     '        print(f"  Done in {time.time()-_t7:.0f}s"); raise RuntimeError("broken after the fit")\n')], "test_9"),
    ("c9_r2_formatted_again", "correction 9 formats a missing R² of validation again",
     "console.py", [('_r2v7 = "n/a" if r7.r2_validation is None else f"{r7.r2_validation:.4f}"',
                     '_r2v7 = f"{r7.r2_validation:.4f}"')], "test_9"),
]


def main(commit):
    shutil.rmtree(W, ignore_errors=True)
    os.makedirs(W + "/base")
    os.makedirs(W + "/t")
    subprocess.run("git -C %s archive %s gp_elite | tar -x -C %s/base" % (REPO, commit, W), shell=True, check=True)
    for f in ("test_corrections_1_5_1.py", "test_corrections_1_5_1_unchanged.py"):
        subprocess.run("git -C %s show %s:tests/%s > %s/t/%s" % (REPO, commit, f, W, f), shell=True, check=True)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    runner = ("import sys; sys.path.insert(0, sys.argv[1]); import gp_elite; "
              "assert gp_elite.__file__.startswith(sys.argv[1]), gp_elite.__file__; "
              "import pytest; sys.exit(pytest.main(['-p', 'no:cacheprovider', '-q', '--tb=no', '-k', sys.argv[2], "
              "sys.argv[3] + '/test_corrections_1_5_1.py', sys.argv[3] + '/test_corrections_1_5_1_unchanged.py']))")
    print("the tests of %s on mutants of gp_elite/ of %s (Python %s)" % (commit, commit, sys.version.split()[0]))
    for name, what, mod, reps, k in [("none", "no mutation (control)", None, [], "test_")] + MUTANTS:
        d = os.path.join(W, name)
        shutil.copytree(W + "/base", d)
        for old, new in reps:
            p = os.path.join(d, "gp_elite", mod)
            src = open(p).read()
            assert src.count(old) == 1, (name, old, src.count(old))
            open(p, "w").write(src.replace(old, new))
        out = subprocess.run([sys.executable, "-c", runner, d, k, W + "/t"], cwd=W, env=env,
                             capture_output=True, text=True)
        last = [l for l in out.stdout.splitlines() if l.strip()][-1:]
        verdict = "caught" if out.returncode == 1 else ("NOT caught" if out.returncode == 0 else "rc=%d" % out.returncode)
        if name == "none":
            verdict = "all pass" if out.returncode == 0 else "FAILS rc=%d" % out.returncode
        print("%-30s %-11s %-8s %s | %s" % (name, verdict, k, " ".join(last), what))


if __name__ == "__main__":
    main(sys.argv[1])
