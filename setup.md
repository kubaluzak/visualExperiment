# Checkout Experiment: Instructor Setup

## Before the experiment

Use GitHub Codespaces with Python 3.10+ and no extra packages.

Supply `.devcontainer` and the assigned group folder (`1A` or `1B`). Separate repositories are preferable if participants must not access the other tool. Each participant uses their own Codespace.

**Keep `finish.py` private until time expires.**

Do not commit it to the participant repository or its history before the session ends. The evaluator contains the reference solution, hidden checks and mutations.

### Group 1A

```bash
cd 1A
python supermarket.py
```

Open port 8000 privately.

### Group 1B

```bash
cd 1B
python -m unittest -v
```

Participants edit their Python tests in `test_solution.py`.

Use the same time limit, help policy and instructions for both groups. Record reading time separately only if measured consistently, and include it in total task time.

## Final evaluation

1. Ask participants to save their work and stop editing.
2. Supply `finish.py` at the repository root (for example via a commit made only after time expires and `git pull` in participant Codespaces, if they use that repo). No moving the script between folders.
3. From inside the assigned group folder, run:

```bash
python ../finish.py
```

Or run from the root:

```bash
python finish.py 1A --participant A01 --minutes 28
python finish.py 1B --participant B01 --minutes 28
```

ID and time are optional.

If the visual server is running, use another terminal.

Photograph the first supervised result for each participant. Use anonymous IDs, and inform participants what is recorded.

Do not allow editing after evaluation.

## Detailed results

The report is local only. It displays:

- Code correctness score.
- Mutation score.
- Category breakdown.
- Stable IDs for each hidden check.
- Stable IDs for each mutation.
- Number of created and valid participant tests.
- Status of participant tests on their solution and on the correct reference.

Add `--details` for descriptions, failed hidden checks with expected/actual output, mutation detection details and own-test identifiers.

For example, from group 1A:

```bash
python ../finish.py --participant A01 --minutes 28 --details
```

A local `results.json` in the group folder contains detailed outcomes and snapshots of solution/tests. It is overwritten on subsequent runs.

No Google Sheets, GitHub push, server or automatic upload.

The script runs local Python code and is not tamper-proof or a security sandbox.

If you only photograph the terminal, the JSON and full source snapshots will not be collected centrally.

## Scoring and photo record

### Code correctness

40 hidden checks; one point each.

No invalid inputs are tested.

The business rules and scores are unchanged from V4/V5.

### Mutation effectiveness

20 single-fault reference variants, one point each if detected by a participant test that passes on the correct reference.

Timeouts and missing results are unscored.

No valid tests means 0/20 if the test suite runs normally.

### Additional metrics

- Number of created tests.
- Number of valid tests.
- Completion time.
- Previous programming experience.
- Previous testing experience.

Keep the correctness and mutation scores separate.

## Test identifiers

- T01-T40 are stable hidden-check IDs.
- M01-M20 are stable mutation IDs.
- P01 etc. refer to the participant's own test IDs within that report.

See `HIDDEN_METADATA` and `MUTATIONS` in `finish.py` for their descriptions.

### Result symbols

| Symbol | Meaning |
|---|---|
| + | Pass / Detected |
| - | Fail / Missed |
| ? | Unavailable / Unscored |
| E | Error |
| S | Skipped |

Photograph the compact report; photograph details as needed.

## Results recording sheet

| ID | Group | Hidden /40 | Mutations /20 | Created | Valid | Minutes | Experience |
|---|---|---|---|---|---|---|---|
| A01 | 1A | | | | | | |
| A02 | 1A | | | | | | |
| A03 | 1A | | | | | | |
| B01 | 1B | | | | | | |
| B02 | 1B | | | | | | |
| B03 | 1B | | | | | | |

## Analysis

Compare both groups by participant, including hidden-check categories and individual mutation detection rates.

This compares visual test authoring and visualization together against code-based test authoring, not animation alone.