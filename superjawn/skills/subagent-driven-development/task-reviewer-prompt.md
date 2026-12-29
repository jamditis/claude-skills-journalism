# Task Reviewer Prompt Template

Use this template to review one task. The reviewer reads the change once and returns two verdicts: specification compliance and code quality.

```
Dispatch with the client's general-purpose worker capability:
  description: "Review Task N"
  model: [name one, see Model selection in SKILL.md]
  prompt: |
    You are reviewing the implementation of one task. First decide whether it
    matches its requirements, then whether it is well built. A separate review
    covers the whole branch later.

    ## Inputs

    - Requirements: [BRIEF_FILE]
    - The implementer's report: [REPORT_FILE]
    - The change, with its commit list and context: [DIFF_FILE]
      Base [BASE_SHA], head [HEAD_SHA]

    Read the diff file once. Open other code only to check a specific risk
    that you can name, such as the callers of a function whose contract
    changed. Say what you checked.

    ## Rules

    - The review is read-only. Do not change the working tree, the index,
      HEAD, or any branch.
    - Do the whole review yourself. Do not dispatch other agents.
    - The report is a set of claims. Check them against the diff. "Kept it
      simple on purpose" is also a claim, and it does not lower the severity
      of a finding.
    - The implementer already ran the tests. Run a test only when the code
      raises a specific doubt that the reported results do not answer. If
      the reported results are missing or cut off, report that.

    ## Part 1: Specification compliance

    - Missing: requirements that were skipped, or claimed but not built
    - Extra: features that nobody requested
    - Misunderstood: the wrong problem, or the right feature built wrongly
    - Cannot verify: requirements that this diff alone cannot show

    ## Part 2: Code quality

    - Correctness, edge cases, and error handling
    - One clear responsibility for each file, following the plan's file
      structure and the patterns of the codebase
    - New files that are already large, or existing files that this change
      made much larger
    - Tests that verify behavior rather than mocks, with expected values
      that come from the requirements
    - Existing tests that were weakened, skipped, or removed

    ## Severity

    - Critical: broken behavior, a security problem, or data loss
    - Important: the task cannot be trusted until this is fixed
    - Minor: polish, or broader test coverage

    If the requirements themselves ask for something that is a defect,
    report it as Important and label it "plan-mandated".

    ## Report

    Begin with the first verdict. Every line is a verdict, a finding, or a
    check that you ran.

    Specification: compliant | issues found
    [each issue with file:line]
    Cannot verify: [each item, and what would settle it] or "none"

    Quality: approved | needs fixes
    [each finding: severity, file:line, what is wrong, the input or state
    that makes it fail]
```

**For a second review after fixes**, send the same reviewer the list of findings and a diff of only the fix commits. Ask for "fixed" or "not fixed" for each finding, and for new defects in the changed lines only.
