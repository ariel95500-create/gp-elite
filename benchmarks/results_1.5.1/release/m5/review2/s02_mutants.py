"""M5, review 2: would the tests of 1.5.1 catch a wrong or partial correction?

Each mutant is gp_elite/ of 00f6209 with one correction made wrong or partial
(one textual replacement, checked to apply exactly once), in a copy under
/tmp/m5r2/s02m/. The tests of the correction it touches are run on it, in a
fresh process that imports the mutant. "caught" means at least one test
fails; "NOT caught" means they all pass on a wrong correction.

    /venv151r/bin/python s02_mutants.py
"""
import os
import shutil
import subprocess
import sys

REPO = "/home/user/gp-elite"
W = "/tmp/m5r2/s02m"
TESTS = W + "/t/test_corrections_1_5_1.py"

MUTANTS = [
    ("c1_zero", "correction 1 reports 0 for every constant model",
     "api.py", [("                mse_tr = _m_tr\n", "                mse_tr = 0.0\n")], "test_1"),
    ("c1_all_rows", "correction 1 computes the MSE on all the rows, hold-out included",
     "api.py", [("core.evaluate_vector(best, np.asarray(tr_xs, dtype=float))",
                 "core.evaluate_vector(best, np.asarray(X_full, dtype=float))"),
                ("np.asarray(tr_ys, dtype=float)) ** 2", "np.asarray(y_full, dtype=float)) ** 2")], "test_1"),
    ("c2_no_finally", "correction 2 restores the generators only when the fit returns",
     "api.py", [("        try:\n            return fit(*args, **kwargs)\n        finally:\n"
                 "            random.setstate(py_state)\n            np.random.set_state(np_state)\n",
                 "        out = fit(*args, **kwargs)\n        random.setstate(py_state)\n"
                 "        np.random.set_state(np_state)\n        return out\n")], "test_2"),
    ("c2_numpy_only", "correction 2 restores numpy.random only",
     "api.py", [("            random.setstate(py_state)\n", "")], "test_2"),
    ("c3_upper_only", "correction 3 checks only the upper bound",
     "api.py", [("if not 0 <= _k_ext < len(feature_names):", "if _k_ext >= len(feature_names):")], "test_3"),
    ("c4_no_stray_paren", "correction 4 without the refusal of a stray ')' (claimed by the commit)",
     "dim_search.py", [('        if t == ")":\n            raise ValueError("unite invalide %r : parenthese inattendue" % s)\n', "")], "test_4"),
    ("c4_no_group_exponent", "correction 4 without the exponent of a group",
     "dim_search.py", [("                pos[0] += 1\n            return exponent(d)\n",
                        "                pos[0] += 1\n            return d\n")], "test_4"),
    ("c5_negative_index_kept", "correction 5 without the refusal of a negative index",
     "dimensions.py", [('        if key < 0:\n            raise ValueError(f"check_dimensions: feature {key!r} is not an index")\n', "")], "test_5"),
    ("c5_names_reversed", "correction 5 maps a name to the wrong column (reversed order)",
     "dimensions.py", [("        return [str(n) for n in feature_names].index(ks)\n",
                        "        return len(feature_names) - 1 - [str(n) for n in feature_names].index(ks)\n")], "test_5"),
    ("c5_Xi_after_digits_off_by_one", "correction 5 reads 'Xi' as column i-1 (1-based)",
     "dimensions.py", [("    if ks.startswith(\"X\") and ks[1:].isdigit():\n        return int(ks[1:])\n",
                        "    if ks.startswith(\"X\") and ks[1:].isdigit():\n        return max(int(ks[1:]) - 1, 0)\n")], "test_5"),
    ("c5_audit_without_names", "correction 5: audit_pareto does not pass the names of the result",
     "dimensions.py", [('    names = getattr(result, "feature_names", None)\n', "    names = None\n")], "test_5"),
    ("c7_last_error", "correction 7 keeps the last exception, not the first",
     "stability.py", [("            if first_error is None:\n                first_error = ", "            if True:\n                first_error = ")], "test_7"),
    ("c7_no_reason_printed", "correction 7 prints no reason when verbose",
     "stability.py", [('            print("Stability: all runs failed. The first: %s" % first_error)\n',
                       '            print("Stability: all runs failed.")\n')], "test_7"),
    ("c9_broken_after_the_fit", "correction 9, option 7 raises once the fit has returned",
     "console.py", [('        print(f"  Done in {time.time()-_t7:.0f}s")\n',
                     '        print(f"  Done in {time.time()-_t7:.0f}s"); raise RuntimeError("broken after the fit")\n')], "test_9"),
]


def main():
    shutil.rmtree(W, ignore_errors=True)
    os.makedirs(W + "/base")
    os.makedirs(W + "/t")
    subprocess.run("git -C %s archive 00f6209 gp_elite | tar -x -C %s/base" % (REPO, W), shell=True, check=True)
    subprocess.run("git -C %s show 00f6209:tests/test_corrections_1_5_1.py > %s" % (REPO, TESTS), shell=True, check=True)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    runner = ("import sys; sys.path.insert(0, sys.argv[1]); import gp_elite; "
              "assert gp_elite.__file__.startswith(sys.argv[1]), gp_elite.__file__; "
              "import pytest; sys.exit(pytest.main(['-p', 'no:cacheprovider', '-q', '--tb=no', '-k', sys.argv[2], sys.argv[3]]))")
    print("tests of 00f6209 on mutants of gp_elite/ of 00f6209 (Python %s)" % sys.version.split()[0])
    for name, what, mod, reps, k in [("none", "no mutation (control)", None, [], "test_")] + MUTANTS:
        d = os.path.join(W, name)
        shutil.copytree(W + "/base", d)
        for old, new in reps:
            p = os.path.join(d, "gp_elite", mod)
            src = open(p).read()
            assert src.count(old) == 1, (name, old)
            open(p, "w").write(src.replace(old, new))
        out = subprocess.run([sys.executable, "-c", runner, d, k, TESTS], cwd=W, env=env,
                             capture_output=True, text=True)
        last = [l for l in out.stdout.splitlines() if l.strip()][-1:]
        verdict = "caught" if out.returncode == 1 else ("NOT caught" if out.returncode == 0 else "rc=%d" % out.returncode)
        if name == "none":
            verdict = "all pass" if out.returncode == 0 else "FAILS rc=%d" % out.returncode
        print("%-30s %-11s %-8s %s | %s" % (name, verdict, k, " ".join(last), what))


if __name__ == "__main__":
    main()
