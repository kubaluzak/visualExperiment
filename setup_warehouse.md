# The Warehouse Challenge: Instructor Setup

Keep the original `1A`, `1B` and `research/finish.py` unchanged. Add `2A`, `2B` and `research/finish2.py`. The instructor-only files must not be in the participant repository or its history before the end of their corresponding task. If the repository contains both testing methods, participants can technically inspect the other method; use separate repositories if that matters for your study.

## Assignment

| Cohort | Task 1 | Task 2 |
|---|---|---|
| A | 1A (visual) | 2B (Python) |
| B | 1B (Python) | 2A (visual) |

Use the same participant ID for both tasks. Use equal time limits and instructions. Stop the supermarket server before starting the warehouse server because both use port 8000. Use a private forwarded port.

## Evaluation and submission

Copy the existing Supabase Edge Function URL from `research/finish.py` into `RESULTS_URL` in `research/finish2.py`. Do not copy the password or any private key into the script. The existing function and database schema accept groups 2A/2B and derive task number 2 from the group. No database changes are needed if the original schema/function is unchanged.

After the time limit, ask everyone to save and stop editing, then release `research/finish2.py`. If using Git to release it, participants must receive that commit. From the repository root:

```bash
python research/finish2.py 2A
python research/finish2.py 2B
```

Run only the command for the assigned group. From inside `2A` or `2B`:

```bash
python ../research/finish2.py
```

The script prompts for the anonymous participant ID (when upload is configured) and shared experiment password. It saves `results.json` in the group folder before uploading. The server records `created_at` when the report arrives, not the exact end of programming. An optional `--minutes` argument records independently measured time. Inform participants about collection of their code and tests. Do not collect unnecessary personal data.

For upload failure, after instructor approval, retry from the repository root with the correct group:

```bash
python research/finish2.py 2A --retry-upload
```

For local testing only, append `--local-only`. For extra console details, append `--details`. The evaluator executes participant code locally and is not a security sandbox. Supervise submissions. A shared password does not authenticate individual participants.

## Scoring

40 hidden checks: weight 8, capacity 8, fragile restrictions 8, shipping 12, integration 4.

20 single-fault mutants; only participant tests that pass on the reference solution count for detection.

Report correctness and mutation detection separately.

The initial solution passes 4/40 (10%); the supermarket initial solution passes 14/40 (35%), so baseline scores and task difficulty are not identical.

Pilot both tasks and analyze results by task as well as by testing method.