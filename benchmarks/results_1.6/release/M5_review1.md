# M5, first independent review: the documents against the records (5 December 2026)

An agent that had seen none of the work checked the claims about 1.6.0 of
the two READMEs, the 1.6.0 entry of the CHANGELOG, the pages changed since
v1.5.1 in both languages, the limits, the paper and the record of the
release, HEAD 3353b2b. It recomputed every figure it could from the raw
records with scripts of the standard library that import nothing of the
engine and run no fit (`m5/review1/`, with a ledger of the 179 claims
checked), compared the French pages with the English ones sentence by
sentence, and read GitHub through GET requests only. Every figure equals
its record; one time does not. It disclosed that a search showed it files
of the M5 of 1.5.1 and that it opened one record of it, on which no claim
of the review rests, and that it read no review of 1.6. It reported 12
findings (`m5/review1_report.md`). Each was checked against the code or the
record it names, and holds. Each is corrected or answered below.

| # | Finding | What was done |
|---|---|---|
| 1 | The documents say the finders choose their columns past eight columns; under the defaults only the columns of one sign are used: the one call of V1 on every column belongs to E2, off by default, so V1 acts only past six columns of one sign; `compare.txt` counts 38 tables where V1 can act, the code 32 | Checked in `gp_elite/seeds.py` (lines 491, 1363, 1388, 1284, 1440) and `gp_elite/state.py` (`_E2_SEEDS = False`). The limits, the CHANGELOG, the features pages and the READMEs say "more than six columns of one sign", that the finders use only the columns of one sign, and that V1 does nothing on columns that change sign. `compare.txt` and the list of M3 are records, left as they ran: the release README says their rule is wider than the code (32 of 45, not 38) and that it changes no criterion |
| 2 | The documents explain the lower counts by the machine ("fewer generations") with no committed record; "so such fits find a little less" is causal; the README of the release gives M1's machine BogoMIPS and L3 it never recorded; the paper says "a slower machine" without saying than what | `m2/machines.py` (`.txt`): on the same jobs and engines, the fits at their budget make fewer generations on the machine of the restart, never more (a median of 72.5 against 112 on F41, 65 against 87 in Dvar with 20 added variables), and the counts of the same suites are lower by 0 to 4. It is cited where the documents say "fewer generations". The CHANGELOG gives the medians and the counts instead of the causal sentence. The release README says M1 and the campaign of V1 recorded the model name only. The paper says "a machine slower than that of the earlier releases" |
| 3 | M2 does not report the binomial seeds, nor the exact laws by equation for every equation, which the plan asks | `m2/added_by_equation.py` (`.txt`): the binomial, elementary and noise-tolerant seeds by cell and version (binomial 0 -> 40 with 20 added), the exact laws of every equation of Dvar and k20u, and every formula that takes in an added variable. The records of the benches of 1.4 hold no binomial seed; the release README says so. A deviation from the plan, reported to the author |
| 4 | Point 9 sets figures of two machines side by side without saying so | Point 9 says, in both languages, that the release measurement ran on a machine slower than that of the size study |
| 5 | "The start of a fit takes 1.4 to 1.5 times as long" holds for the three cells of Dvar only (k20u 0.57, TF78 with added variables 1.67 and 0.49) | The CHANGELOG: "in the three cells of Dvar, the start of a fit takes 1.4 to 1.5 times as long" |
| 6 | The record of the release says "To come" for M4, which HEAD has done | The release README gives M4 (353 passed under each Python, twine) and the Tests run on 3353b2b; the run on the commit of the release is checked at the end |
| 7 | The account of the stops: "about 03:16" though the cell wrote a record at 03:17:13; the times at 02:17 and 14:52 have no record; "every 45 minutes" is true of M2 only; the sentence on the background task has no record and the earlier explanation did not hold | The release README: after 03:17 UTC; which times come from a log and which were read with `uptime -s` at the time (`m5/after/uptime.txt` records the one of 14:52); the copies of M3 at 03:55 and 04:25; the cause of the stops not known, the explanation of 8be2ddb not established |
| 8 | The architecture page says `dimensions` does not change, though C6 changed it in 1.6 | Both pages: the modules the split of 1.5 did not change, of which 1.6 changes `dimensions` (`max2` and `min2`) |
| 9 | "A fit returns the models of 1.5.1" up to six columns is true of the API, not of the console after an import (C8); the CHANGELOG says `evolve` keeps the memories "for its first generation" | The features pages: a fit of the API, where a table has at most six columns of one sign. The CHANGELOG: `evolve` keeps them for the run that follows; it cleared them when it started |
| 10 | "Mode 5 works since 1.6" has no run of mode 5 behind it: the tests replace the search by a stand-in | `m5/after/mode5_run.sh` (`.txt`): the script that recorded the two faults of 1.5.1 (`../c10/console_bugs.sh`), run on the wheel of 1.6.0 with the defaults (15:54 UTC): in an empty folder and in a folder with the shared grammar, which it loads before its search, mode 5 ends with exit 0, its final result, its verification on the famous values and the export of its grammars, where 1.5.1 ended on an `IndexError` or stopped before its search |
| 11 | The paper reports 1.6.0 but its disclosure stops at November and its date is 23 November | The disclosure: between May and December 2026. The date is set at gate 18, with that of `CITATION.cff` |
| 12 | `CITATION.cff` gives 1.6.0 the date of 1.5.1 | Set at gate 18 with the date of the release, as for 1.5.1; the release README says so |
