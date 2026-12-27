# When a repair benchmark undoes an earlier fix

Two repairs can pass the same tests even when one undoes an earlier fix. This package links the task histories to the tests that distinguish those repairs. It includes the audit sample, recorded test outcomes, scoring lists and code for all five figures.

**Ainiyaer Xilali and Yutian Chen** | Fudan University | Version 1.0.0

**Cite this version**  
Ainiyaer Xilali and Yutian Chen (2026). *Replication package for When a repair benchmark undoes an earlier fix* (v1.0.0). Zenodo. [10.5281/zenodo.25675651](https://doi.org/10.5281/zenodo.25675651)

## Quick start

Run the following commands in a fresh copy on Linux with Python 3.10 or later. The first command checks the files and reproduces the report. The second requires Matplotlib. We tested with Python 3.10.12 and Matplotlib 3.5.1.

```bash
bash verify.sh
(cd figures && MPLBACKEND=Agg python3 figures.py)
```

The report must match EXPECTED.txt byte for byte. See [SCHEMA.csv](SCHEMA.csv) for the table inventory.

## Recount the recorded results

Extract the whole archive, open its root directory and run

    python3 reproduce.py

Use Python 3.10 or later with assertions enabled. The recount needs the standard library and reads only local files. It checks the recorded observations and recomputes the comparisons. Running the original projects requires the upstream versions and environments described in the supplement.

The final lines identify 121 supported V2 pairs involving 106 target tasks from 63 repositories in nine languages. Only selected tasks were executed. With the published tests and scoring lists, six of the seven V2.1 replays give both repairs full credit. With scoped tests and rebuilt lists, all seven credit the upstream repair alone.

For Pyomo and PySTAC, the public trace edits reconstructed locally pass under both evaluations. The final two rows show the intervention separately. We deliberately added a historical reversal to each of the eight reconstructions. The released rules accepted all eight variants and the rebuilt rules accepted none. These are controlled comparisons on two tasks. The original service verdict for OpenMDAO #2718 remains unresolved.

## Follow the evidence

| Question | Files | What can be checked |
|---|---|---|
| Where does a pair come from? | legacy/check/census.csv, matches-v2.csv, confirmed.csv, branches.csv and related file tables in the same directory | Candidate pairs, file comparisons and the branch and merge decisions. Count distinct target tasks after filtering. |
| How far does the screen reach? | legacy/verify.py, legacy/checkmore.py, legacy/check, legacy/predecessors | Release comparisons, controls and discovery overlap. The directory name legacy denotes the first stage of this study. |
| What does the sample measure? | recompute.py, check/sample.csv, check/audit.csv and check/evidence.csv | Sampling membership, counts and finite-population intervals. Only whole production and test files outside the PR count. The two samples overlap. |
| Which changes affect the score? | legacy/events, legacy/check/ablation.csv, legacy/check/shell-reports.jsonl and replay-scope.csv | Repeated executions, scoring by test source and list, selected builder comparisons and which V2.1 tasks were replayed. |
| Which tests change roles? | linkage.py, records, scoring-linkage.csv and affected-names.csv | Rebuild the maps from observations and compare the result with the two CSV files. Of the 74 task/name pairs missing credit, 28 have explicit failures. |
| What happens to agent edits? | check/traced.csv, patch-groups.csv, reports.jsonl and agent-runs.csv under check | Within-task patch groups, interventions and outcomes by task, run and scoring policy. The 16 reconstructions across four tasks represent 14 distinct patches. |

The program labels B, D, R and U correspond to start (base), stock (distributed), trim (edits on PR paths) and upstream. For the tests, stock and trim distinguish distributed files from the PR-scoped files. The release list uses published requirements and rerun denotes a rebuilt list. F denotes recovery and K denotes preservation. Missing evidence stays separate from an explicit failure. A trailing x on an agent reconstruction denotes the controlled reversal. Two observations of a program are repetitions.

## Use the two tools independently

To build a list from the two observations at each endpoint, run these commands from the archive root.

    cd legacy
    python3 rebuild.py events/pyomo__pyomo-2849/start0.json events/pyomo__pyomo-2849/start1.json events/pyomo__pyomo-2849/trim0.json events/pyomo__pyomo-2849/trim1.json

For a new collection, invoke the following from the legacy directory with your own input.

    python3 screen.py tasks.jsonl > leads.jsonl

Each line should be a JSON object containing repo, instance_id, patch and test_patch. Parquet input additionally requires DuckDB. The optional --catalog argument supplies partner tasks from an earlier collection. Check PR scope and file contents before interpreting a lead. See the supplement for the source evidence and execution protocols.

## Render the figures

From the archive root, with Matplotlib installed, run

    cd figures
    python3 figures.py

Figures 1 through 5 are origin.pdf, plan.pdf, scope.pdf, pyomo.pdf and decisions.pdf in that order. The diagrams and annotations are authored in the plotting script. The data panels read the two CSV files under figures/data. See PROVENANCE.md for the source material and transformations.

## Reuse

See [LICENSE.md](LICENSE.md) for the terms covering original code, data and documentation, and [PROVENANCE.md](PROVENANCE.md) for third-party sources.
