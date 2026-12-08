# Review 2 of 1.6.0: notes so far (written 7 December, after two restarts)

Reviewed: HEAD f33311975704b8109e56480dfc17b6c904de6201, branch
claude/peaceful-knuth-4q7m4p. The files of review 1 have not been read.

## Checked so far

- The wheel in /venv16r: its 28 `gp_elite/*.py` are byte-identical to HEAD's
  (sha256 compared file by file); `git diff 22cfebd..HEAD -- gp_elite` is
  empty, so the measured candidate is the engine of HEAD.
- Code read at HEAD and in `git diff v1.5.1..HEAD -- gp_elite`: seeds.py (V1:
  `_screen_columns`, `_v1_first`, `_binomial_forms`, `_elem_flib`,
  `_elem_inverse_forms`, `_elem_inverse_forms_w`, `_elem_log_scan`,
  `_elem_trig_forms`, `_elem_aexp_forms`, `_elementary_forms(_n2)`,
  `_make_*_seeds`, `_make_tolerant_seeds`), state.py (`_E2_SEEDS = False`,
  `_KEEP_LIBRARIES`), dimensions.py (C6), memory.py + search.py (C8),
  parallel.py (C10), console.py (C11, C12, modes 1, 3, 4, 5), core.py
  `__main__` (command line), api.py (seed handling, hold-out), data.py
  (scalers), search.py `_split_holdout`, datasets.py
  `generate_syracuse_dataset`.
- Tests read: tests/test_v1_columns.py, tests/test_corrections_1_6.py,
  tests/test_corrections_1_6_console.py, the change of
  tests/test_speed_equivalence.py.
- Documents read: CHANGELOG `## 1.6.0`, README.md, README.fr.md,
  LIMITATIONS.md (diff, preamble, points 9 to 12), docs/features.md,
  docs/usage.md, docs/units.md, docs/measurements.md (diffs), the plans,
  results_1.6/README.md, release/README.md.
- Records read: m2/compare.txt, m2/limits_figures.txt, m2/machines.txt,
  m2/examine_changes.txt, m3/point9.py and point9.txt,
  release/table_columns.py.

## Verified so far (no finding)

- V1 below its limits: `_v1_first` returns None at `len(cols) <= limit`,
  no ranking; trig and aexp keep `len(cols) <= 8` pairs as in 1.5.1. Below
  six columns of one sign (binomial) and eight (elementary) the code is that
  of 1.5.1 operation for operation, on the rows the finder receives.
- From 23 columns of one sign the binomial library of one and two columns
  passes 4,096 (4n + 8n(n-1) = 4,140 at n = 23; 3,784 at 22).
- The elementary finders and the binomial one use only the columns that keep
  one sign; the only call on every column is `_elem_aexp_forms` (E2), off by
  default (`state._E2_SEEDS = False`) and not reachable from the API.
- API scaling by default is shift-free (divide by max|x|): it keeps signs.
- C6: dimensions.py returns the common dimension of `max2`/`min2`; the API's
  pools (physical, trig, full, poly, conserve) hold neither; the cleaner pool
  holding them is used only outside the generic-CSV mode (console problems).
- C10: the worker initializer resets the counter only in the Syracuse mode;
  the pool is made per call of `_evolve_parallel`, so per evolution.
- C11: `generate_syracuse_dataset` builds `ns = arange(n_start, n_end + 1)`,
  rows in order, so `_X_syrac[n - 2]` is the row of n in mode 5.
- C12: the test of `nd_key` is gone; the file is loaded structural_only,
  decay 0.4, as mode 4 does.
- `seed=None`: `_base_seed = seed if seed is not None else 0` and each
  restart seeds `random` and `numpy.random` with `_base_seed + 1000 k`.
- CHANGELOG "the start of a fit takes 1.4 to 1.5 times as long": compare.txt
  gives 0.609/0.437 = 1.39, 0.776/0.519 = 1.50, 1.011/0.739 = 1.37.

## Findings so far (to be confirmed and completed)

1. "Columns of one sign" are counted by the finders on the rows they
   receive: the training rows left after the API's 20 % hold-out
   (`_split_holdout`, RandomState(1234)), and in the weighted noise-tolerant
   passes only the rows where y != 0. The documents state the rule on the
   table: docs/features.md "where a table has at most six columns of one
   sign a fit of the API returns the models of 1.5.1 at equal seed and equal
   work"; README.md l.113-114 "Up to six columns of one sign the finders are
   those of 1.5.1, operation for operation"; LIMITATIONS.md l.85-91. A table
   with six columns of one sign and a seventh that changes sign only on
   hold-out rows gets V1. To be shown by a direct call (screen called;
   model with V1 against the finders with `_v1_first` disabled).
   `table_columns.py` also counts on the bench's training data, before the
   API's hold-out.
2. C8 is wider and narrower than the documents say. The flag is set by any
   `import_grammar` and any `warm_transfer`, so the command line of
   `gp_elite.core` (problems, N-D problems, SYRACUSE) is changed too, not
   only "the console"; after an import evolve keeps all three memories, so
   in mode 5 the seed expression the console deposits in the library of
   fragments ([v17-SEED]) reaches the search only when a grammar file is in
   the folder, and is still emptied without one; the flag is process-wide
   and the next evolve takes it, an API fit included (the C8 test itself
   imports then calls `symbolic_regression`).
3. Tests: no test of the binomial branch at 7 to 22 columns of one sign
   (`lib + [...]`), the one most Dvar tables use; no test of the elementary
   library of f past eight columns (`_elem_flib(cols, first)`); the C8 tests
   look only at the memory of sequences, not at the fragments and co-graph
   the code also keeps; the C11 test checks the prediction against the same
   indexing (`X[n - 2]`) the correction uses.
4. From 45 columns of one sign `_elem_flib` returns None before V1 adds its
   monomials (1 + 4n + 2n(n-1) = 4,141 > 4,096 at n = 45): V1 adds nothing
   to the inverse and logarithm forms there. The documents give no upper
   limit.
5. Point 9's reference "the 150 laws they find without added variables" is
   r1000 of the size study of 1.5 (1.4.0, earlier machine,
   point9.py), not a figure of the release measurement in which the
   documents place it.

## Done after the third start (7 December)

- recompute_m2_m3.py/.txt: every figure of M2 and M3 quoted so far equals
  the raw records (F41 170/168, U41 174, N1/N10 150/94 and 150/93, TF78
  212 (202+10), 224 under units, TS14 8, TF78N 37/28 and 37/31, TPT10
  107/103, k5/k10/k20/k20u 141/139/105/110 -> 157/160/154/157, tfk10/tfk20
  41/29 -> 40/40, 1,366 of 1,366 under units, identity 780 fits 0 differ,
  TP 400 models the same, median times 11.06/11.11 and 13.03/13.02 s,
  first-generation ratios 1.394/1.495/1.368, k20_10T 157 = 150 + 7, 6
  formulas with an added variable).
- Note 5 withdrawn: F41 of M2 gives the same 150 first-generation laws as
  r1000 of the size study, for both versions.
- Git order: every test commit precedes its correction; only f42f4eb and
  9a97f1c changed a test after, both documented.
- Finding 1 shown (v1_holdout_rows.py/.txt): the table has six columns of
  one sign, the training rows seven; V1 screens once (160 x 7) and the fit
  returns X0 / (1 + X1 * X2 / X3); with `_v1_first` disabled (the finders of
  1.5.1) it returns 0.0291065 + 1.24779 * X0 * exp(-0.936457 * sqrt(X1) *
  sqrt(X2) / sqrt(X3)). With the sign change on a training row, no screen.
- Finding 2 shown (c8_mode5_deposit.py/.txt): mode 5 run for real up to
  evolve's decision; without a grammar file 0 fragments kept although the
  console printed "[SEED] Seed expression deposited"; with the file, the 6
  fragments of that expression and the grammar are kept.

- Suite: 353 passed in 305.55 s (pytest_suite.txt), tests from git archive
  HEAD, /venv16r.
- French pages (LIMITATIONS, caracteristiques, mesures, unites,
  utilisation, architecture, README) match the English sentence by
  sentence; paper figures equal the records; architecture line counts equal
  wc -l for the 19 modules.
- New finding: the door gp_elite.core does not pass on _KEEP_LIBRARIES
  (core_door_keep_libraries.py/.txt), against docs/architecture.md:85-88.
- elem_flib_limit.txt: 4,409 monomials at 44 columns, None at 45.
- v1_cost_wide.txt: the screen alone 0.15, 0.70, 4.87 s at 25, 50, 100
  columns (1,000 rows, one BLAS thread); no finding.
- V1 campaign figures of the CHANGELOG recounted from v1/campaign/*.jsonl.

## Still to do (at the time of writing the above)

Recompute the figures of M2/M3 from the raw records; the two direct calls
(finding 1, finding 2); the git order of tests and corrections; the test
suite once; the French pages against the English; paper.md; architecture
pages; the ledger; the report.
