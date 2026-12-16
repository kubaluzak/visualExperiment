# Checkout Experiment - Instructor Setup

## Experiment objective

Compare visual test case creation with traditional Python testing
in terms of implementation correctness and testing effectiveness.

## Repository structure

```text
Checkout-Experiment/
    .devcontainer/
        devcontainer.json

    1A/
        README.md
        solution.py
        testing.py
        supermarket.py
        index.html
        my_tests.json

    1B/
        README.md
        solution.py
        testing.py
        test_solution.py
```

Keep the following file outside the participant repository:

```text
researcher/
    finish.py
```

Do not distribute finish.py before the end of the experiment.

Prefer two separate repositories if participants should not
have access to the other group's testing tool.

## Environment

- GitHub Codespaces.
- Python 3.10 or later.
- No external Python dependencies.
- Each participant uses their own Codespace.

## Group 1A: Visual testing

Participants implement three functions in solution.py.

They create customer test cases using the graphical application.

Start the application:

```bash
cd 1A
python supermarket.py
```

Open port 8000 in the Ports tab.

Keep port visibility Private.

Participants can:

- Create customer scenarios.
- Configure customer age and arrival time.
- Configure shopping lists.
- Configure product availability.
- Specify expected results.
- Run individual tests with animation.
- Skip animations.
- Run all tests without animation.
- Inspect expected and actual results.

Tests are automatically saved to my_tests.json.

No completed test cases are provided.

## Group 1B: Traditional testing

Participants implement the same three functions in solution.py.

They create customer test cases manually in test_solution.py.

Navigate to the assigned folder:

```bash
cd 1B
```

Run the tests:

```bash
python -m unittest -v
```

Participants use the provided test skeleton and assert_case helper.

One test method represents one complete customer scenario.

No completed test cases are provided.

## Experimental procedure

Suggested schedule:

| Stage | Duration |
|---|---:|
| Environment setup | 5 minutes |
| Reading instructions | 5 minutes |
| Implementation and testing | 30 minutes |
| Final evaluation | 2 minutes |
| Questionnaire | 3 minutes |

Total duration: 45 minutes.

Use the same time limit for both groups.

Assign participants randomly, taking prior Python
and testing experience into consideration.

Participants should work independently and use
only their assigned testing tool.

Apply the same rules regarding external resources,
AI tools and instructor assistance to both groups.

## Final evaluation

When the time limit expires:

1. Ask participants to stop editing.
2. Ask participants to save their files.
3. Distribute finish.py.
4. Ask participants to place it in their assigned folder.
5. Ask participants to run:

```bash
python finish.py
```

6. Record the results.
7. Do not allow further changes to submissions.

Keep the submitted solutions and tests for verification
if possible.

## Evaluation metrics

### Code correctness

The evaluator runs 40 hidden checks against
the participant's implementation.

| Category | Checks |
|---|---:|
| Entry restrictions | 6 |
| Product availability and order | 5 |
| Wine restrictions | 5 |
| Promotional milk | 6 |
| Checkout selection | 14 |
| Integration | 4 |
| Total | 40 |

Code correctness score:

Passed hidden tests / 40 * 100

Each passed check is worth one point.

### Test effectiveness

The evaluator uses 20 intentionally faulty versions
of the reference implementation.

Participant tests are first executed against
the correct reference implementation.

Only tests that pass on the reference implementation
are used for mutation detection.

A mutation is detected if at least one valid
participant test detects the intentional fault.

Mutation score:

Detected mutations / 20 * 100

Timeouts and infrastructure errors are reported
as unscored rather than counted as detections.

### Additional metrics

- Number of created tests.
- Number of valid tests.
- Completion time.
- Previous programming experience.
- Previous testing experience.

## Results recording sheet

| ID | Group | Hidden /40 | Mutations /20 | Created | Valid | Time | Experience |
|---|---|---|---|---|---|---|---|
| A01 | 1A | | | | | | |
| A02 | 1A | | | | | | |
| A03 | 1A | | | | | | |
| A04 | 1A | | | | | | |
| A05 | 1A | | | | | | |
| B01 | 1B | | | | | | |
| B02 | 1B | | | | | | |
| B03 | 1B | | | | | | |
| B04 | 1B | | | | | | |
| B05 | 1B | | | | | | |

## Post-experiment questionnaire

Use a scale from 1 to 5.

1 = Strongly disagree
5 = Strongly agree

1. Creating test cases was easy.
2. Running tests was easy.
3. Understanding failed tests was easy.
4. The testing tool helped me identify bugs.
5. Testing required significant mental effort.
6. I am confident that my implementation is correct.
7. I would use this testing method again.

## Analysis

Compare the participant-level results of both groups.

Primary outcomes:

- Code correctness.
- Mutation score.

Secondary outcomes:

- Number of created tests.
- Number of valid tests.
- Completion time.
- Questionnaire responses.

Do not combine code correctness and mutation score
into a single score.

The experiment compares visual test authoring and
visualization with traditional code-based test authoring.
It does not isolate the effect of animation alone.

## Technical notes

The animation displays the actual results returned
by the participant's implementation.

The application does not calculate correct answers
or enforce supermarket business rules.

Each customer scenario is independent.

There are exactly three fixed checkouts:

- Checkout 1: Children, ages 0-17.
- Checkout 2: Adults, ages 18-64.
- Checkout 3: Seniors, ages 65 and older.

All checkouts are always open.

There are no queues, checkout configurations
or eligible checkout lists.

The evaluator is not a security sandbox.
Run participant code only in an appropriate environment.

Keep the application port private.

Supervise final evaluation because local results
and evaluator files can technically be modified.

Pilot both group environments before the experiment.