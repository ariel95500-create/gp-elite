# Release 1.6.0, M5, review 1: the claims of the documents against the records

Reviewed: branch `claude/peaceful-knuth-4q7m4p`, HEAD
`3353b2b047279cde9fe6ed4f3cc322c7c06536e3` (5 December 2026). Read-only: no
file outside `benchmarks/results_1.6/release/m5/review1/` and this report was
changed, no git command that writes was run, nothing of `gp_elite` was
imported and no fit was run. The scripts, their outputs and the ledger are in
`m5/review1/`; every script runs with the system Python, standard library
only: `python3 -I <script>.py > <script>.txt` from that folder.

## What was checked

Claims checked, one line each in `m5/review1/claims_ledger.txt` (179):

| document | claims |
|---|---|
| `README.md` | 19 |
| `README.fr.md` (each against its English sentence) | 8 |
| `CHANGELOG.md`, `## 1.6.0` | 33 |
| `LIMITATIONS.md` (the paragraph on 1.6: 17; point 9: 8) | 25 |
| `LIMITATIONS.fr.md` | 14 |
| `docs/features.md`, `docs/fr/caracteristiques.md` | 7 + 6 |
| `docs/units.md`, `docs/fr/unites.md` | 2 |
| `docs/usage.md`, `docs/fr/utilisation.md` | 3 |
| `docs/measurements.md`, `docs/fr/mesures.md` | 5 |
| `docs/architecture.md`, `docs/fr/architecture.md` | 4 |
| `paper/paper.md` | 4 |
| `benchmarks/results_1.6/release/README.md` | 41 |
| the plan of the release against the records | 7 |
| `CITATION.cff` (outside the list, published with the package) | 1 |

Figures recomputed, counting a figure each time a document quotes it: 403
(README.md 16, README.fr.md 16, CHANGELOG 59, LIMITATIONS.md 51,
LIMITATIONS.fr.md 51, the two features pages 12, the two measurements pages
34, the two architecture pages 44, the paper 18, the release README 85
figures and 17 times), about 125 distinct values: every count, median, ratio
and line count from the raw records, the logs or git, by
`recompute_m2.py`, `recompute_point9.py`, `recompute_other.py`,
`machines.py`, `timeline.py` and `en_fr_numbers.py`, with code written for
this review (it does not reuse `compare_m2_1.6.py` or `point9.py`). Every
figure equals its record. One time does not: "about 03:16 UTC" (finding 7).

What I could not check, and why:
- That V1 never acts on a table of more than eight columns with at most six
  of one sign (finding 1): no fit may be run in this review, so this rests on
  reading the code; no committed record holds such a table where V1 could be
  seen acting or not, beyond the tables of TR25 (consistent with the code).
- That mode 5 of the console now runs to its end with its search (finding
  10): no record of such a run, and no fit may be run here.
- The causes of the stops of the container, the "task waiting in the
  background", and the times the container came back at 02:17 and 14:52 UTC
  on 5 December: they are outside the records (finding 7).
- The hardware of M1 beyond its model name, which is all M1 recorded
  (finding 2).
- The first run of M2 (lost with its records) and whether the bytes of M1's
  wheel "cannot be made again": nothing left to check them against.
- The CI was read outside the repository with `gh api` (GET only,
  `m5/review1/ci_runs.txt`): the Tests run on 3353b2b (596) completed with
  success. The release commit, on which the plan wants the workflow green,
  does not exist yet. PyPI was not queried; the hash of the 1.5.1 wheel was
  read from `results_1.5.1/release/publish/after/publication.txt`.
- One note on independence: while looking for a record of `seed=None`, a
  search listed files of the M5 of 1.5.1, and I opened one record of it
  (`results_1.5.1/release/m5/review2/s04_c2_random_state.txt`). No claim of
  this review rests on it (ledger RM01 cites the code and the audit of 1.5).
  I read no review of 1.6.

## Findings, by importance

### 1. What V1 does: the documents say the finders choose their columns on any table of more than eight columns; under the defaults they do so only on columns of one sign

Where:
- `LIMITATIONS.md:85-86`: "Version 1.6 lets the seed finders choose their
  columns on a table of more than six columns of one sign or more than eight
  columns." Same in `LIMITATIONS.fr.md:94-95`: "sur une table de plus de six
  colonnes d'un même signe ou de plus de huit colonnes".
- `CHANGELOG.md:6-8`: "Past six columns of one sign for the binomial finder,
  and past eight columns for the elementary one, 1.5.1 limited the
  combinations of columns it tried".
- `docs/features.md:7-9`: "past six columns of one sign for the binomial
  finder, and past eight columns for the elementary ones";
  `docs/fr/caracteristiques.md:8-10`: "et de huit colonnes pour les
  chercheurs élémentaires".

What is wrong: the elementary finder ranks and limits the columns of one
sign, as the binomial finder does. `m5/review1/v1_trigger.txt` lists every
call of `_v1_first` in `gp_elite/seeds.py` at HEAD: the binomial finder
(line 496), the inverse forms (774, 926), the logarithm scan (1057) and the
pairs of the sine (1152) all receive `cols`, built at lines 491, 1363 and
1388 as `[j for j in range(X.shape[1]) if np.all(X[:, j] > 0) or
np.all(X[:, j] < 0)]`, and the callers at 1372, 1374, 1405, 1407 and 1409
pass that list. The one call that ranks every column (line 1284) is the
exponential of E2, added to the kinds only when `state._E2_SEEDS`
(`seeds.py:1440`), which is `False` (`gp_elite/state.py:47`): E2 is one of
the changes of 1.4 that were not adopted (point 11 of the limits). A table
with more than eight columns of one sign has more than six, so under the
defaults V1 can act only on a table with more than six columns of one sign.
A table whose columns change sign, standardised data for instance,
gets nothing from V1 however many columns it has, while the limits tell the
reader it does past eight.

The records agree as far as they go: on the tables of TR25 with ten columns
and none of one sign, which `m2/compare.txt` marks "V1 can act"
(`tr 1028_SWD`, `tr 229_pwLinear`, `tr 666_rmftsa_ladata`, `tr solar_flare`,
`trraw 229_pwLinear`, `trraw solar_flare`), both versions place the same
number of seeds (TR25: elementary 0 and 0, noise-tolerant 0 and 0; TR25raw:
0 and 0, 7 and 7); and M3 saw V1 act
only on a table of 20 columns, all of one sign
(`m3/tables_record/tables.jsonl`, 3 events `v1_acts`). The rule "more than
six of one sign or more than eight" also drives `table_columns.py`,
`public_figures.py` and both plans; there it only made the lists wider than
needed, which is harmless for M2 and M3, but `compare.txt`'s "tables of more
than six columns: 45 (V1 can act on 38)" counts 6 tables with no column of
one sign; by the code, V1 can act on 32 of the 45.

Fix: "on a table of more than six columns of one sign" in the limits, and
"past eight columns of one sign" for the elementary finder in the CHANGELOG
and the features pages; it would help the reader to add that V1 does nothing
on columns that change sign.

### 2. The documents explain the lower counts by the machine with claims no committed record makes

Where and what:
- "where such a fit makes fewer generations" (`README.md:116-117`,
  `README.fr.md:116-117`), "a fit that runs to its budget of 30 s makes fewer
  generations there" (`CHANGELOG.md:49-50`, release `README.md:64-65`), and the
  same in `LIMITATIONS.md:92-93`, `LIMITATIONS.fr.md:101-103`,
  `docs/measurements.md:81-83`, `docs/fr/mesures.md:84-86`. No committed
  record compares the generations of the two machines; the release README's
  evidence is the processor (`rebuild/machine_20261204T1110.txt`) and the 47
  minutes of TP against 30. The claim is true when recomputed
  (`m5/review1/machines.txt`): on the same jobs, the fits of 1.5.1 at their
  budget make a median of 86.5, 89.5, 87 and 69 generations in the campaign
  of V1 (earlier machine) and 65.5, 66, 65 and 51 in M2 (k5, k10, k20,
  k20u), fewer in 66 of 66, 68 of 68, 99 of 99 and 93 of 103 fits; on F41,
  1.4.0 in the release of 1.4 made 112 and 1.5.1 in M2 72.5.
- `CHANGELOG.md:50-51`: "so such fits find a little less with both
  versions". A causal claim with no record behind it. Recomputed
  (`machines.txt`), same version and same jobs, earlier machine then the
  machine of the restart: F41 171 -> 170, F41N1 152 -> 150, F41N10 95 -> 94,
  TF78 214 -> 212, TF78 under units 228 -> 224, U41 174 -> 174; Dvar with
  1.5.1 144 -> 141, 139 -> 139, 108 -> 105, 110 -> 110, and with the engine
  of 1.6 160 -> 157, 160 -> 160, 156 -> 154, 158 -> 157. Ten of fourteen
  lower by 1 to 4, four equal, none higher: consistent with the sentence, but
  all but one within the "up to three fits" that the README of 1.5.1 gave as
  what a budget of 30 s moves between two campaigns of the same version
  (`git show v1.5.1:README.md`), and not in any record of the release.
- Release `README.md:60-62`: "where the machine of M1 and of the campaigns
  of 1.5 and 1.6 reported an "Intel(R) Xeon(R) Processor" (BogoMIPS 5400, L3
  480 MiB, `../../results_1.5/size/machine_20261123T2111.txt`)". M1 and the
  campaign of V1 recorded the model name only (`M1.log:1`, `v1/campaign/
  campaign.log:1`: "Model name: Intel(R) Xeon(R) Processor, 4 cores"); no
  lscpu of either is committed. BogoMIPS 5400 and L3 480 MiB are recorded for
  the size study of 1.5 and the releases of 1.3 and 1.4
  (`results_1.4/release/m2/machine_*.txt`), not for M1 or the campaign of
  1.6.
- `paper/paper.md:265`: "Version 1.6.0, measured beside 1.5.1 on a slower
  machine" does not say slower than what.

Fix: commit a comparison of the two machines on the same jobs (as
`machines.py` does) and cite it where the documents say "fewer
generations"; drop "so such fits find a little less with both versions" or
cite that record with its size; in the release README say that M1 and the
campaign of V1 recorded the model name only; in the paper, "slower than that
of the earlier releases".

### 3. M2 does not report what the plan asks to report beside the criteria: the binomial seeds, and the exact laws by equation

`PLAN_RELEASE_1.6.md:135-142`: "Reported beside: ... the seeds placed,
elementary, binomial and noise-tolerant, by suite and version; ... on Dvar
and k20u, the exact laws by equation, and the returned formulas that take in
an added variable." `m2/compare.txt` reports elementary and noise-tolerant
seeds only, for every suite and cell; the binomial seeds are reported
nowhere. The records of the benches of 1.4 (`campaignR_*.jsonl`) hold no
binomial seed at all; those of the added variables hold it in
`trace.binomial_seed`, which gives (`recompute_m2.txt`, counted from
`var_*.jsonl`): 1.5.1 k5 30, k10 30, k20 0, k20u 0, tfk10 12, tfk20 1;
1.6.0 40, 40, 40, 40, 12, 12. That is the finder V1 changes most (40 of the
50 laws lost with 20 added came from it, `PLAN.md:38-40`). The exact laws by
equation are given only
where the counts differ, and the formulas that take in an added variable as
counts. The release README does not mention the gap. Fix: report the
binomial seeds from the traces for Dvar, k20u and TF78 with added variables,
and say that the records of the benches of 1.4 do not hold them; or record
the deviation for gate 18.

### 4. Point 9 sets figures of two machines side by side without saying so

`LIMITATIONS.md:282-296` (and `LIMITATIONS.fr.md:310-325`) give, for the size
study, 1.4.0's "144, 139 and 108 exact laws against 168, and ten times the
time gives 120", then for the release "157, 160 and 154 exact laws against
141, 139 and 105" and "ten times the time gives 157". The size study ran on
the earlier machine and M2 and M3 on the machine of the restart; `m3/
point9.py` says so in its docstring ("on the machine of that study, faster
than the one of the release of 1.6"), point 9 does not. A reader who has
just read that 1.5.1 returns the models of 1.4.0 at equal work sees 144 and
108 become 141 and 105 with no reason given, and two "ten times the time"
figures that are not the same amount of work. The paragraph on 1.6 at the top
of the page mentions the slower machine, but point 9 stands alone. Fix: one
clause in point 9, in both languages, that the release measurement ran on a
slower machine than the size study.

### 5. The CHANGELOG states the cost of V1 at the start of a fit more widely than measured

`CHANGELOG.md:28`: "the start of a fit takes 1.4 to 1.5 times as long". True
of the three cells of Dvar (1.394, 1.495, 1.368, `recompute_m2.txt`), the
cells of the criterion. In the same bullet, k20u is named, where the median
time to the first generation is 0.570 times 1.5.1's; in TF78 with 10 and 20
added variables it is 1.671 and 0.491 times. Fix: "in the cells of Dvar, the
start of a fit takes 1.4 to 1.5 times as long".

### 6. The record of the release is behind its records at HEAD

Release `README.md:160-162`: "## M4, M5 and gate 18 / To come." HEAD 3353b2b
committed M4: `m4/summary.txt` gives 353 passed under 3.9.25, 3.11.18 and
3.14.6 against the wheel 393d7f68..., and `twine check --strict` passing on
both files. The README says nothing of it, nor of the Tests run on 3353b2b
(596, success, read outside the repository, `ci_runs.txt`). The plan's last
condition of M4, the workflow green on the commit of the release, is still to
come. Fix: add M4 to the README.

### 7. The account of the stops in the release README says a little more than the records

Release `README.md:67-77`:
- "about 03:16 UTC on 5 December (back at 03:54)": the cell wrote a record at
  03:17:13 (`timeline.txt`: 117 records, the last at 03:17:13, the next at
  04:00:25), so the stop came after 03:17:13. "Back at 03:54" (03:54:55) is
  in the message of 5a42ae3 only.
- "it was resumed with its disk at 02:17 and 14:52 UTC on 5 December, with
  nothing running": no uptime is recorded for either. 02:17 is consistent
  with `m3/prepare.log:1` (load 0.00 0.00 0.00 seven minutes after M2 ended
  at a load of 3.52); 14:52 rests only on the gap between d34fd92 (04:25:50)
  and 72744f1 (14:53:14).
- "Its records were copied into the repository about every 45 minutes":
  true of M2 (11:14 to 02:09); in M3 the first copy came at 03:55, 71 minutes
  after the start and after the stop.
- "Why the container stopped is not known; from 13:50 on, a task waiting in
  the background was kept running, renewed every 30 minutes." No record holds
  the task. The message of 8be2ddb gave a cause ("was stopped after 13:15
  when none did: a task now waits in the background at all times"); the stop
  of 5 December during the cell, under that task, contradicts it. "Not
  known" is right; the README could say the earlier explanation did not hold.
Fix: "after 03:17 UTC"; say which times come from records and which from
the session; drop or source the sentence on the task.

### 8. The architecture page now reads as if `dimensions` did not change in 1.6

`docs/architecture.md:17` now gives the modules "with their lines in 1.6.0",
and `docs/architecture.md:46-49` still says "Around the engine, the modules
that 1.4.0 already had do not change: `api` ..., `dimensions` and
`dim_search` ..." (same in `docs/fr/architecture.md:47-50`). The sentence was
written for the split of 1.5; `gp_elite/dimensions.py` changed in 1.6 (C6,
7 lines, `recompute_other.txt`). Fix: "did not change in the split", or name
C6.

### 9. "A fit returns the models of 1.5.1" up to six columns: not for the console after an import, which C8 changes

`docs/features.md:11-13`: "so on a table of up to six columns a fit returns
the models of 1.5.1 at equal seed and equal work", and `docs/features.md:73`:
"Up to six columns, the models of 1.5.1 at equal seed and equal work" (same
in `docs/fr/caracteristiques.md:12-14` and `:77`). True of the API. C8 changes
the models of the console after an import of a grammar or a transfer between
the problems of its benchmark, at any number of columns
(`gp_elite/search.py:240-246`; `memory.py:1335, 1387`); mode 1 imports
`grammar_shared_base.json` before each run (`console.py:674-676`), so a run of
mode 1 with that file in the folder is not the run of 1.5.1. Fix: "a fit of
the API". Close to it, `CHANGELOG.md:62`: "`evolve` keeps, for its first
generation, a grammar the console imported" reads as if the memories were
kept for one generation; they are kept for the whole of the next run, once.

### 10. "Mode 5 works since 1.6" has no run of mode 5 behind it

`docs/usage.md:56-57`: "Mode 5, the flight time of the Collatz sequence,
works since 1.6"; `docs/fr/utilisation.md:61-62`: "fonctionne depuis la 1.6";
`docs/features.md:75-76`: "two in mode 5 of the console, which now runs to its
end" (fr `:79-80`). The faults of 1.5.1 are recorded
(`c10/console_bugs.txt`), and the tests of C11 and C12 pass, but they replace
the search by a stand-in (`tests/test_corrections_1_6_console.py:9-10`: "The
search itself is not run: evolve is replaced by a stand-in"). No record shows
mode 5 run with its search to its end on 1.6.0, with or without a grammar in
the folder (which, with C8 and C12, now changes its search). Fix: one run of
mode 5 on the wheel, recorded, or "its verification and its export no longer
fail".

### 11. The paper reports 1.6.0 but its disclosure and date stop in November

`paper/paper.md:292-294`: "The assistant was Claude (Anthropic), used across
several model versions between May and November 2026." The work of 1.6.0 the
paper now reports (`paper.md:70-72`, `:235-238`, `:265-270`) was done from 3 to
5 December 2026 (`git log 523df11..3353b2b`). The front matter keeps "date: 23
November 2026" (`paper.md:17`). Fix: "between May and December 2026", and the
date at gate 18.

### 12. CITATION.cff gives 1.6.0 the release date of 1.5.1

`CITATION.cff:14-15`: "version: 1.6.0" with "date-released: 2026-12-03", the
date of 1.5.1 (from 22cfebd). Outside the documents listed for this review,
but published with the package. Fix at gate 18, with the date and the name.

## Areas where nothing is wrong

- The table and figures of the two READMEs: all recomputed, all equal.
- The figures of the CHANGELOG entry: all recomputed, all equal (the
  wording is in findings 1, 2, 5, 9).
- The paragraph on 1.6 in the limits and the figures of point 9: all
  recomputed, all equal; the 150 laws found at the first generation in k5,
  k10, k20, k20u and at ten times the time are the same set as those of the
  size study without added variables.
- The new sentences of the paper: all figures equal.
- English against French: the 1.6 text says the same thing on every page, no
  figure in one language only (`en_fr_numbers.txt`); the French measurements
  page writes "Mesurées côte à côte" where the English names 1.5.1, as its
  earlier sentences do.
- "The recorded formula ... to the bit (780 fits)": exact; 4 of the 780 have
  their formula recorded to its first 160 characters, and their size, error,
  R² and generations are equal too.
- M1, the rebuild, the reproducible build, M2's twenty criteria, the fits
  examined, M3's list, tables and cell, M4's records: as their records say.
- Order in git: the plan (064d6b4) before M1, the comparison (d4f62df) before
  M2, `compare.txt` committed (46f44d4) before its reading (43fa856), the list
  of M3 (645130f, 02:44:36) before the first record of the cell (02:45:00).
- The architecture counts (19 modules, 62 names): equal.
