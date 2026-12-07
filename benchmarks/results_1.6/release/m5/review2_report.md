# Release 1.6.0, M5: review 2

Reviewer: a second agent who had seen none of the work. The files of review 1
(`m5/review1_report.md`, `m5/review1/`, `M5_review1.md`) were not read before
this report was written. The review was interrupted twice by restarts of the
container (6 December 18:03 and 7 December 09:31 UTC); what was done before
the second restart is in `m5/review2/notes_so_far.md`, and every check whose
output was lost was run again.

## What was reviewed

HEAD f33311975704b8109e56480dfc17b6c904de6201, branch
claude/peaceful-knuth-4q7m4p. The 28 files `gp_elite/*.py` of the installed
wheel (`/venv16r`, Python 3.11.18) are byte-identical to HEAD's (SHA-256 file
by file), and `git diff 22cfebd..HEAD -- gp_elite` is empty: the measured
candidate is the engine of HEAD, so the direct calls below test the code read.

## What was checked

- Claims: 87 lines in `m5/review2/claims_ledger.txt`, one claim each, with
  verdict and evidence: README.md and README.fr.md (18), the `## 1.6.0` entry
  of CHANGELOG.md (22), LIMITATIONS.md and its French version (14), the pages
  of docs/ changed since v1.5.1 in both languages (features, measurements,
  units, usage, architecture: 14), paper/paper.md (3), the records of the
  release the documents cite (3), the code claims of the plans and of the
  record of 1.6 (9), the tests and their history (4).
- Figures: every figure of the two READMEs, of the CHANGELOG entry, of the
  new paragraphs and point 9 of LIMITATIONS.md, of the pages of measurements
  and of the paper, recomputed from the raw records with my own script
  (`m5/review2/recompute_m2_m3.py`, output `.txt`), not with the project's
  comparison scripts: `m2/campaignR_*.jsonl`, `tp_*.jsonl`, `tpt10_*.jsonl`,
  `var_*.jsonl`, `table_columns.jsonl`, `m3/var_k20_10T_1.6.0.jsonl`,
  `results_1.5/size/campaign.jsonl` (r1000), `baseline_tf78_counts.txt`, and
  the campaign of V1 (`v1/campaign/dvar_*.jsonl`, `conf_*.jsonl`).
  `m2/machines.txt` and `m2/limits_figures.txt` were read, not recomputed.
- Code read at HEAD and in `git diff v1.5.1..HEAD -- gp_elite`: seeds.py
  (`_screen_columns`, `_v1_first`, `_binomial_forms`, `_elem_flib`, the
  inverse, logarithm, sine and E2 finders, `_elementary_forms(_n2)`,
  `_make_*_seeds`, `_make_tolerant_seeds`), state.py, dimensions.py (C6),
  memory.py and search.py (C8), parallel.py (C10), console.py (C11, C12, and
  modes 1, 3, 4, 5), the command line of core.py, the door of core.py, api.py
  (seeding, scaling, hold-out), data.py (scalers), search.py
  (`_split_holdout`), datasets.py (`generate_syracuse_dataset`), config.py
  (pools).
- Tests: tests/test_v1_columns.py, tests/test_corrections_1_6.py,
  tests/test_corrections_1_6_console.py and the change of
  tests/test_speed_equivalence.py read; their history read with `git log` and
  `git show --stat`. The suite run once, as M4 runs it (a `git archive` copy of
  tests/ outside the repository, the installed wheel, `python -I -m pytest`):
  353 passed in 305.55 s (`m5/review2/pytest_suite.txt`).
- Direct calls of the installed wheel on synthetic tables or with the console
  (scripts and outputs in `m5/review2/`): `v1_holdout_rows.py` (4 fits of 3
  generations), `c8_mode5_deposit.py` (mode 5 run up to the start of
  `evolve`, twice), `core_door_keep_libraries.py`, the limit of `_elem_flib`
  (`elem_flib_limit.txt`), the time of the screen on 25, 50 and 100 columns
  (`v1_cost_wide.py`, `.txt`).
- Each French page compared with its English page sentence by sentence:
  README, LIMITATIONS (the new paragraph and point 9), caracteristiques,
  mesures, unites, utilisation, architecture.

## What could not be checked, and why

- 1.5.1 itself was not run: the brief allows the installed 1.6.0 wheel only.
  Where a finding needs the models of 1.5.1, they are those of 1.6.0 with
  `seeds._v1_first` replaced by a function returning None. Every branch of V1
  sits behind `_v1_first` (seeds.py:441-446, 496-501, 774, 926, 1057, 1152,
  1284), and the other changes of 1.6 do not touch an API fit without units,
  so this gives the finders of 1.5.1; it is still an emulation.
- The one-sign counts of the real tables of M2 (R7raw, TR25raw) on the
  training rows the API keeps after its hold-out: the data cache of PMLB did
  not survive the restarts, and no download was made.
- The Tests workflow on GitHub (runs 523 to 596) was not read.
- The second half of the C12 claim (a rule of the grammar naming a terminal
  the problem lacks cannot place it, `next_op`, `build_top_down`) was not
  checked.
- No fit was run on a wide table to its end; only the screen was timed.
- The notebooks and the case studies were not read: they are not in the
  scope of M5 in the plan, and M3 found no figure of theirs from a table
  where V1 can act.

## Findings, ranked by importance

### 1. The documents state where V1 acts on the table; the code decides on the rows the finders receive, and a table of six columns of one sign can get V1 and another model than 1.5.1's

What is wrong. The documents give the limit of V1, and the identity with
1.5.1 below it, as a property of the user's table:

- docs/features.md:11-14: "up to these limits the finders are those of
  1.5.1, operation for operation, so where a table has at most six columns
  of one sign a fit of the API returns the models of 1.5.1 at equal seed and
  equal work"; docs/features.md:74-75: "Up to six columns of one sign, the
  API returns the models of 1.5.1 at equal seed and equal work"; the same in
  docs/fr/caracteristiques.md:13-16 and 79-80;
- README.md:113-114: "Up to six columns of one sign the finders are those
  of 1.5.1, operation for operation"; README.fr.md:113-114;
- LIMITATIONS.md:85-88: "Version 1.6 lets the seed finders choose their
  columns on a table of more than six columns of one sign; ... On the others
  the finders are those of 1.5.1, operation for operation";
  LIMITATIONS.fr.md:94-97;
- release/README.md:143-151 ("V1 acts only past six columns of one sign")
  and `release/table_columns.py`, which counts the columns of one sign on the
  data the bench passes to the API.

The finders count the columns of one sign on the rows they receive
(seeds.py:491-492 and 1363-1364): the training rows `evolve` keeps after the
API's hold-out of 20 % (search.py:281, `_split_holdout`, rows drawn with
`RandomState(1234)`), and, in the weighted noise-tolerant passes, only the
rows where y is not zero (seeds.py:483-487, 1357-1359). A column that changes
sign only on hold-out rows is of one sign for the finders.

Evidence (`m5/review2/v1_holdout_rows.py`, `.txt`): 200 rows, 7 columns drawn
in [1, 5], y = x0 / (1 + x1 x2 / x3); the sign of column 6, which plays no
part, is flipped on one row.
- Flipped on a hold-out row (row 5): the table has 6 columns of one sign, the
  training rows 7. 1.6.0 calls `_screen_columns` once, on 160 rows and
  columns [0..6], places the binomial seed
  `(X0 / (1.0 + (4.96792 * ((X1 * X2) / X3))))` and returns
  `X0 / (1 + X1 * X2 / X3)`. With the finders of 1.5.1 (`_v1_first`
  disabled): no binomial seed, and the fit returns
  `0.0291065 + 1.24779 * X0 * exp(-0.936457 * sqrt(X1) * sqrt(X2) / sqrt(X3))`.
  Same seed (0), same work (3 generations), different model.
- Flipped on a training row (row 0): 6 columns of one sign on the training
  rows, no call of the screen, and both return `X0 / (1 + X1 * X2 / X3)`.

So "where a table has at most six columns of one sign a fit of the API
returns the models of 1.5.1" is false for such tables. The measured identity
is not affected: M2 checked it on tables of at most six columns of any sign
(2,882 fits, 780 of them without a budget reached, 0 different, recomputed),
and fewer than seven columns on the table means fewer than seven on any of
its rows. The case needs a column whose non-positive values all fall in the
20 % of hold-out rows (one such value: one chance in five).

What would fix it: state the guarantee as measured, on tables of at most six
columns; say that a column counts as of one sign on the training rows the
finders receive (after the hold-out), so that a column that changes sign on
a few rows may count; or count the signs on the whole table in the code,
which is a change of the engine.

### 2. C8 does more, and less, than the documents say: after an import `evolve` keeps every memory, so the seed expression of mode 5 reaches the search only when a grammar file sits in the folder

What is wrong. CHANGELOG.md:65-68: "`evolve` keeps a grammar the console
imported, and the libraries it carries from one problem of its benchmark to
the next, for the run that follows"; results_1.6/README.md:16 and the commit
7766b1a: "`evolve` keeps what the console gave it, once"; PLAN.md:130-132:
"`evolve` keeps what the console gave it ... Any other run starts empty, as
today". The code (memory.py:1335 and 1387, search.py:240-246) sets one flag
for the whole process after any `import_grammar` and any `warm_transfer`,
and the next `evolve`, whichever it is, keeps the three memories (library of
fragments, co-graph, memory of sequences) instead of emptying them.

Three consequences no document states:
- In mode 5 the console imports the shared grammar when the file is there
  (console.py:974-977), then deposits its seed expression in the library of
  fragments (console.py:1000, "[v17-SEED]"), then calls `evolve`. With the
  file, the deposit is kept; without it, `evolve` empties it, while the
  console prints that it was deposited. Evidence
  (`m5/review2/c8_mode5_deposit.py`, `.txt`, mode 5 run for real, N_MAX 100,
  ultrafast, stopped at the first call after `evolve`'s decision): without a
  file, "[SEED] Seed expression deposited → ..." is printed and 0 fragments
  remain; with a file, the 6 fragments of that expression and the 1 rule of
  the grammar remain. So the start of mode 5 now depends on the file in the
  folder in two ways, the grammar and its own seed, and "keeps what the
  console gave it" is false for the seed when there is no file.
- The command line of `gp_elite.core` (`python -m gp_elite.core` with a
  problem number, an N-D problem or `SYRACUSE`, core.py:670, 730-733,
  816-818) imports the same file before `evolve`; its runs change too. The
  documents speak only of the console.
- The flag is not tied to the console: an API fit that follows an import in
  the same process starts from the imported grammar. The project's own test
  does exactly this (tests/test_corrections_1_6.py:90-100: `import_grammar`,
  then `symbolic_regression`, whose first generation holds the imported
  rule). It needs an import made by hand, so it is narrow, but it contradicts
  "Any other run starts empty".

What would fix it: say in the CHANGELOG and the page of features that after
an import the search starts from all three memories, including the seed mode
5 deposits, and only then; or empty the library of fragments and the co-graph
after an import and deposit the seed of mode 5 in both cases (a change of
the console); and name the command line among the paths C8 changes.

### 3. The tests of 1.6 leave untested several parts of what the documents claim

- V1, the binomial finder from 7 to 22 columns of one sign: the branch that
  adds the monomials of three columns of the six ranked first to the library
  of one and two columns (seeds.py:500-501) has no test. It is the branch
  most tables of Dvar use (5 and 10 added variables give 6 to 16 columns);
  `test_v1_past_23_columns_...` covers only the branch from 23 columns
  (seeds.py:498-499).
- V1, the elementary finders' library of f past eight columns
  (`_elem_flib(cols, first)`, seeds.py:727-730): no test. The only test of
  the elementary side is the sine's pair (seeds.py:1152-1156).
- V1, "unchanged": the tables are of 3, 5 and 6 columns; none of 7 or 8
  columns of one sign, where the binomial finder is past its limit and the
  elementary ones are not.
- C8: the tests look only at the memory of sequences; nothing tests the
  library of fragments and the co-graph, which the transfer carries and which
  `evolve` keeps (finding 2).
- C11: `test_c11_mode_5_checks_the_famous_values_on_the_features_of_the_dataset`
  checks the printed prediction against `X[n - 2, 2]`, the indexing the
  correction itself uses (console.py:1034); it would pass if row n - 2 did not
  hold the features of n. The correction is right
  (datasets.py:239, `ns = np.arange(n_start, n_end + 1)`), checked by reading.
- S: no test compares `seed=None` with `seed=0`; the claim of the READMEs
  (README.md:77-79) holds by the code (api.py:789 and 823-824, no random draw
  between api.py:624 and 824). tests/test_corrections_1_5_1.py:43 checks only
  that the caller's generators are restored.

The order holds: every test was committed before its correction (e6f3ffd
before 7d60e77, 7766b1a, d6111bd; 2aa5c2b before dec0ab5; 1ba9fdb before
f41b474 and 191d623), and the two tests changed afterwards (f42f4eb,
9a97f1c) are the deviations 1 and 6 of results_1.6/README.md.

### 4. The architecture page says the door passes on every name of the shared state; it does not pass on the one 1.6 adds

What is wrong. docs/architecture.md:59 counts "62 names" of the state, the
62nd being `_KEEP_LIBRARIES` (state.py:57, C8), and :85-88 says "a name of
the shared state, read, set or deleted on `gp_elite.core`, is read, set or
deleted in `gp_elite.state`"; docs/fr/architecture.md:60 and 86-89 the same.
core.py, unchanged since 1.5.1, passes on the 61 names of `_STATE_NAMES`
(core.py:530), without `_KEEP_LIBRARIES`.

Evidence (`m5/review2/core_door_keep_libraries.py`, `.txt`): 61 names,
`_KEEP_LIBRARIES` not among them; reading `gp_elite.core._KEEP_LIBRARIES`
raises AttributeError; after `gp_elite.core._KEEP_LIBRARIES = True`,
`gp_elite.state._KEEP_LIBRARIES` is still False, while a name of 1.5
(`_USE_LINEAR_SCALING`) set the same way reaches the state.

What would fix it: add the name to `_STATE_NAMES` (no model changes), or
restrict the sentence to the names of 1.5.

### 5. The description of V1 for users leaves out part of what it does and where it stops

- The pairs of the sine: past eight columns of one sign, the sine's g also
  takes the pairs of the eight columns ranked first (seeds.py:1152-1156); it
  is the part the third test of V1 checks. CHANGELOG.md:10-12 ("adds the
  forms of three columns among those ranked first"), CHANGELOG.md:58-59
  ("the forms of three columns of the binomial and elementary finders past
  their limits"), docs/features.md:7-11 and docs/fr/caracteristiques.md:7-13
  say only the forms of three columns. The plans and the record of the
  release name the pairs.
- The upper limit of the elementary finders: from 45 columns of one sign
  their library of f passes 4,096 monomials and `_elem_flib` returns None
  (seeds.py:725-726) before V1 adds anything (seeds.py:727-730), so V1 adds
  nothing to the inverse and logarithm forms there, as 1.5.1 had nothing
  (`elem_flib_limit.txt`: 4,409 monomials at 44 columns, None at 45; the
  screen still runs, since `_v1_first` is evaluated as the argument). The
  documents give the binomial finder's limit of 23 columns and no limit for
  the elementary ones.
- CHANGELOG.md:9-10: "These finders use only the columns that keep one sign".
  The sine's g of one column takes every column (seeds.py:1151), as in
  1.5.1; what is true is that V1's own parts use only those columns (and E2,
  which ranks every column, is off: state.py:47).

What would fix it: name the pairs of the sine in the CHANGELOG and the page
of features, in both languages; say that from 45 columns of one sign the
elementary finders still try nothing but the sine.

## Areas where nothing is wrong

- Figures: every figure of README.md and README.fr.md, of the CHANGELOG
  entry, of LIMITATIONS.md (the paragraph of 1.6 and point 9) and its French
  version, of docs/measurements.md, docs/features.md and their French pages,
  and of the paper equals the raw records (`recompute_m2_m3.txt`), among them
  F41 170/168, U41 174, 150/94 and 150/93 under noise, TF78 212 (202 + 10),
  224 under units, TS14 8, TF78N 37/28 and 37/31, TPT10 107/103, k5, k10,
  k20, k20u 141, 139, 105, 110 against 157, 160, 154, 157, TF78 with added
  variables 41/29 against 40/40, 1,366 of 1,366 under units, the 780 fits
  identical, the 400 TP models identical at medians of 11.06/11.11 and
  13.03/13.02 s, the ratios 1.39, 1.50, 1.37, 157 = 150 + 7 at ten times the
  time with 6 formulas taking in an added variable, the same 150
  first-generation laws in r1000, in F41 of M2 and in k20 and k20_10T of
  1.6.0, and the campaign figures 108 -> 156, 283 -> 320, 199 -> 255.
- C6, C10, C11 and C12 against the code: as described (C6 and the C12 load
  only in the console's pools and mode 5; C10 only in the Syracuse mode, per
  evolution; C11 on the rows in order). C8 is finding 2.
- `seed=None`: holds by the code (finding 3 for its test).
- The French pages say what the English pages say, sentence by sentence.
- The line counts of the 19 modules in both architecture pages equal the
  files.
- Git order of tests and corrections: as the plan says.
- The test suite: 353 passed against the wheel.
- Cost: no finding. The documents quote the cost of V1 on Dvar only (1.37 to
  1.50 times the start of a fit, equal to the records). On 1,000 rows and one
  BLAS thread the screen alone takes 0.15 s, 0.70 s and 4.87 s at 25, 50 and
  100 columns of one sign (`v1_cost_wide.txt`; a first run beside the test
  suite with the default BLAS threads gave 25.7 s and 72.7 s at 50 and 100,
  an effect of the load). The documents claim nothing beyond 26 columns
  ("Beyond these sizes nothing is measured", LIMITATIONS.md:299).
