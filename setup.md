# Instructor setup: Checkout Experiment

## Repository layout

Create a GitHub repository with the `.devcontainer`, `1A` and `1B` folders as supplied. Do NOT upload `researcher/finish.py` before the experiment. Prefer two separate repositories if you want to avoid participants switching tools: copy the appropriate group folder and the same `.devcontainer` into each repo. No external Python dependencies.

Each participant creates their own private Codespace. Do not share Codespace sessions. Pilot the setup on both group variants before the session.

## Group 1A

1. Open a terminal in Codespaces, run `cd 1A` and `python supermarket.py`.
2. Open port 8000 in the Ports tab (keep visibility Private). Leave the server running; open a second terminal if needed.
3. Read README.md and edit only solution.py. In the web UI, add your own customers, set expected results, save tests, run one with animation or run all without animation. Save Python changes before running. Tests are saved to my_tests.json. No cases are provided at the start.

## Group 1B

1. Open a terminal, run `cd 1B`.
2. Read README.md and edit only solution.py and test_solution.py. Copy the commented test skeleton for each scenario and fill in the values. One test method = one full customer scenario. Use `assert_case(self, case, expected)`.
3. Run `python -m unittest -v` to run the test suite. Save changes first.

## End of experiment

Use the same time limit for both groups. Record participant ID, group, prior Python/testing experience, and time separately. When time ends, ask participants to stop editing and save their files. Then distribute `researcher/finish.py` (e.g. share the file after the timed phase; participants copy it into their group folder). If using a repository for distribution, avoid commands that overwrite participants' work. Run in the group folder: `python finish.py`. Record the four printed metrics on paper. Keep solution and tests for verification if possible. No server or database is needed for assessment. The evaluator is not tamper-proof; supervision is required. Do not let participants revise code after seeing final results.

- Hidden score: 40 checks on participant solution (entry 6, availability/order 5, wine 5, promo 6, eligibility 8, queue choice 6, integration 4). Each check is one point.
- Created tests: unittest methods actually executed, one per scenario. UI saves one test per customer.
- Valid tests: participant tests passing on the reference solution. Invalid tests do not count toward mutation detection.
- Mutation score: 20 single-fault reference variants, one point per variant detected by at least one valid participant test. Timeouts/infrastructure errors are reported as unscored rather than counted as detections. No tests means 0/20.
- Compare participant-level results by group; do not combine the two main scores. This compares visual test authoring + visualization versus code-based authoring, not animation alone.

## Paper record

| ID | Group | Hidden /40 | Mutations /20 | Created | Valid | Time (min) | Prior experience |
|---|---|---|---|---|---|---|---|
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |

## Notes

The web animation replays the participant's actual outputs; it does not calculate the correct answer or enforce business rules. It shows shelf visits and the selected checkout, not real queue processing. Each case resets the store. The UI and manual test scaffold use the same end-to-end testing interface. Hidden checks also inspect individual functions. The evaluator runs participant code locally in temporary folders; it is not a security sandbox. Do not expose the HTTP server publicly or use it to execute unknown code from other users.