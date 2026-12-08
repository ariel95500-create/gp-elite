# M5, second independent review: what the documents say the engine does (5 to 7 December 2026)

An agent that had seen none of the work, and that did not read the files of
the first review before writing its report, checked what the documents say
1.6 does in the engine against the code at HEAD and the diff since v1.5.1,
the tests of 1.6 and their history, and every figure of the documents
against the raw records, HEAD f333119. It was stopped twice by the limits
of use of the account and by restarts of the container, and resumed; what it
had done before the second restart is in `m5/review2/notes_so_far.md`, and
each check whose output was lost was run again. It read the code of V1 and
of the five corrections, ran the suite once against the wheel (353 passed),
made short direct calls of the installed wheel on synthetic tables and ran
mode 5 of the console up to its search, recomputed every figure with its own
script, and compared the French pages with the English ones sentence by
sentence: every figure equals its record and the two languages agree. It
reported 5 findings (`m5/review2_report.md`, a ledger of 87 claims in
`m5/review2/claims_ledger.txt`). Each was checked against the code it
names, and holds. None changes a figure, a criterion or a model measured.
Each is corrected or answered below; no code is changed after the
measurements.

| # | Finding | What was done |
|---|---|---|
| 1 | The documents give the limit of V1 on the table; the finders count the columns of one sign on the rows they receive, the training rows after the hold-out (and, in the weighted noise-tolerant passes, those where y is not zero), so a table of six columns of one sign whose seventh column changes sign only on hold-out rows gets V1 and another model than 1.5.1's (shown on a synthetic table, against an emulation of 1.5.1) | Checked in `gp_elite/seeds.py` (491-492, 1363-1364) and `gp_elite/search.py` (`_split_holdout`). The guarantee is stated as measured, on a table of at most six columns (the identity of M2 was checked on such tables, of any sign); the limit of V1 is stated on the training rows the finders receive, in the limits, the CHANGELOG, the features pages and the READMEs, both languages; the release README says it for `table_columns.py`. Counting the signs on the whole table would be a change of the engine, not made after the measurements: left to the author for a later version |
| 2 | C8 does more and less than documented: after any import or transfer the next `evolve` keeps all three memories, not only the grammar; in mode 5 the seed expression the console deposits reaches the search only when a grammar file is in the folder; the command line `python -m gp_elite.core` imports the file too; an API fit after a manual import starts from it | Checked in `gp_elite/memory.py` (1335, 1387), `gp_elite/search.py` (240-246) and `gp_elite/console.py` (974-1000). The CHANGELOG names the three memories, the three ways an import happens, and what mode 5 does with its seed with and without the file; the features pages name the three memories. Depositing the seed of mode 5 in both cases would be a change of the console, not made after the measurements: left to the author |
| 3 | The tests leave parts of the claims untested: the binomial branch of V1 from 7 to 22 columns of one sign, the library of the elementary finders past eight columns, an "unchanged" table of 7 or 8 columns, the two memories of C8 other than the grammar, C11 checked with the indexing of its own correction, `seed=None` against `seed=0` | Answered: each of these is what M1 to M3 and the runs of M5 measured end to end rather than a unit test (the binomial seeds of Dvar, 0 -> 40 with 20 added, in `m2/added_by_equation.txt`; the identity at most six columns in M2; mode 5 run to its end in `m5/after/mode5_run.txt`), and the review found the code right where it read it (C11, `seed=None`). Adding tests after M4 would change the suite M4 ran; they are left to the author for the next version, listed here |
| 4 | The architecture pages say the door passes on every name of the shared state; `_KEEP_LIBRARIES`, the name 1.6 adds, is not among the 61 names of `_STATE_NAMES`, so it cannot be read or set through `gp_elite.core` | Checked in `gp_elite/core.py` (530). Both pages: the names of the shared state of 1.5 pass through the door; `_KEEP_LIBRARIES` is in `gp_elite.state` only. Adding it to the door would be a change of the code after M4: left to the author |
| 5 | The description of V1 leaves out the pairs of the sine, the limit of the elementary finders from 45 columns of one sign, and "these finders use only the columns that keep one sign" is not true of the sine's forms of one column | Checked in `gp_elite/seeds.py` (725-730, 1151-1156). The CHANGELOG and the features pages name the pairs of the eight columns ranked first for the sine; the CHANGELOG says that from 45 columns of one sign the elementary finders, as in 1.5.1, try nothing but the sine, and that V1 ranks only the columns of one sign (the sentence on "these finders" is gone) |
