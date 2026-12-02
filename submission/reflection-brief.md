# Harness Engineering Capstone — Reflection Brief

## System 1: Claims Intake Agent

### Q1. How does the agent decide when to continue, stop, or hand off a claim?

The function `run()` in `claims_intake/loop.py` decides whether to continue or stop based on the model response’s `stop_reason`: it dispatches the requested tool and continues when the reason is `tool_use`, and returns the final result when the reason is `end_turn`. Unexpected stop reasons are treated as errors rather than silently continuing.

This avoids relying on a fixed number of turns as the primary stopping mechanism. The implementation is in `Build a Claims Intake Agent with a stop_reason-Driven Loop/exercises/03-dynamic-decomposition/solution/claims_intake/loop.py`.

### Q2. How are tool failures handled?

The tools return structured errors, including fields such as `is_error`, `error_category`, and `is_retryable`. This gives the agent information it can use to distinguish recoverable failures from errors that require escalation. The relevant implementation is in the System 1 solution’s `claims_intake/tools.py`.

### Q3. What happened during the run?

Run `20261202_010301` used Haiku 4.5 and had an estimated cost of **$0.1295**. Of the eight claims, four were routed and four were escalated. Claims 1, 4, and 7 reached the backstop and were escalated, although the fixtures expected them to be routed.

The stolen-bike claim trace shows four `tool_use` turns followed by an `end_turn` on turn five. Claim 2 used five turns and cost **$0.0213**.

The run summary is in `system1/run_20261202_010301/summary.md`, and the trace is in `system1/run_20261202_010301/traces/claim_02_stolen_bike.jsonl`. The test output is in `system1/tests.log`.

### Q4. What did the tests establish?

The updated test suite passed **30 tests**. The anti-pattern test checks that a fixed integer-literal turn cap is not used as the primary stopping mechanism. The loop instead follows the model’s stop reason, with budget limits providing additional token and wall-clock bounds.

The test output is in `system1/tests.log`.

The README’s sample expectation is seven routed claims and one escalated claim, at approximately **$0.05**. The observed run differed from that expectation, so the results should be treated as an implementation/evaluation gap rather than evidence that the sample outcome was achieved.

---

## System 2: Retail Support Context Strategy

### Q5. How much did context compression reduce the prompt size?

The baseline context contained **38,708 tokens**. The assembled context contained **16,823 tokens**, a reduction of **56.54%**.

The assembled context included 204 tokens of extracted Case Facts, 364 tokens for the resolved refund, 484 tokens for the resolved subscription, and 15,789 tokens for the active issue. The refund and subscription sections are summarized because they are resolved history; the Case Facts block is extracted to preserve compact facts needed to answer questions. The active section, the largest at 15,789 tokens, is kept byte-exact so details such as the new card's last four digits and the status token survive unchanged. The `test_active_segment_byte_exact` test verifies that preservation; the passing test log is `system2/tests.log`.

The run’s budget data is in `system2/run_20261202-005822/budget.json`.

### Q6. Did the evaluation pass?

The main evaluation passed **6/6** checks. The control evaluation removes the Case Facts block: Q6 then fails while Q1 passes. That regression shows the extracted facts provide information beyond what is repeated in the active section, rather than merely duplicating it. This remaining weakness should not be hidden by reporting only the successful score.

The evaluation outputs are `system2/run_20261202-005822/eval.jsonl` and `system2/run_20261202-005822/eval_control.jsonl`.

### Q7. What did the tests establish, and where is the compressor implemented?

The test suite passed **30 tests**. The compressor implementation is located at:

`Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/04-assemble-and-locate/solution/retail_context/compressor.py`

The test output is in `system2/tests.log`.

---

## System 3: Claude Code Project Configuration

### Q8. How is the React rule scoped?

The React rule is stored at `system3/.claude/rules/react.md`. Its frontmatter scopes the rule to `src/components/**/*` and `src/pages/**/*`, so the instructions apply to the relevant React source areas rather than indiscriminately to every file in the repository. A glob-based path rule is preferable to a directory-level `CLAUDE.md` for conventions that cut across folders: the glob follows matching files wherever they live, while a directory-level file applies only within its own directory tree. This follows the preference recorded in `system3/CLAUDE.md` for rules with globs.

### Q9. How is the deployment-check skill isolated and constrained?

The deployment-check skill is stored at `system3/.claude/skills/deploy-check/SKILL.md`. Its frontmatter uses `context: fork` to isolate the investigation from the parent conversation context.

The skill’s actual `allowed-tools` configuration is:

```yaml
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash(git status:*)
  - Bash(git diff:*)
  - Bash(git log:*)
  - Bash(git rev-parse:*)
  - Bash(git ls-files:*)
  - Bash(gh pr view:*)
  - Bash(gh pr checks:*)
```

This limits the skill to read-oriented inspection commands. It can inspect repository state, diffs, history, tracked files, pull-request details, and CI checks, but it does not have `Write`, push, or deploy tools.

The `context: fork` setting keeps verbose discovery output out of the parent session. The skill returns a concise structured verdict and check details rather than transferring raw status output, full diffs, or long check logs.

### Q10. How is project guidance organized?

The project-level guidance is in `system3/CLAUDE.md`, with additional rules and skills organized under `system3/.claude/`. The standards directory is `system3/.claude/standards/`.

The project documentation also describes the possibility of user-level guidance, such as `~/.claude/CLAUDE.md`. That is an example of a user-level configuration location, not a claim that such a file exists in this evidence workspace.

The System 3 validator reported `OK`, and the test suite passed **35 tests**. Evidence is in `system3/validator.log` and `system3/tests.log`.

---

## System 4: Multi-Shift Quality Monitoring

### Q11. How does the system query recent defects efficiently?

The defect query uses a parameterized timestamp filter, descending timestamp order, and a limit:

```sql
SELECT * FROM defects WHERE ts > ? ORDER BY ts DESC LIMIT ?
```

A timestamp index supports the query. The test `test_defects_since_uses_index_and_does_not_load_full_table` checks that the implementation uses the index rather than loading the full table.

The relevant source is in:

`Build a Multi-Shift Quality Monitoring System with Claude Orchestration/04-fork-scratchpad/solution/shift_monitor/`

### Q12. How does recovery decide whether to resume or start fresh?

The recovery logic resumes an incomplete manifest only when its last step is within the 30-minute recovery window. An empty manifest, a completed manifest, or a manifest whose last step is older than the window causes the system to start fresh.

The implementation is in `Build a Multi-Shift Quality Monitoring System with Claude Orchestration/04-fork-scratchpad/solution/shift_monitor/recovery.py`.

A fresh start with the findings captured in the manifest injected as a summary can be more reliable than resuming stale partial work: it retains known results without depending on intermediate state that may no longer be valid. Forked investigations are isolated as well: `fork.py` copies the base hot state into a fork-specific folder, each fork writes to its own scratchpad, and merging appends entries to the main scratchpad without rewriting existing entries. The base hot-state file is never rewritten by the fork or merge. The tests `test_fork_for_hypothesis_copies_state_without_mutating_base` and `test_merge_findings_appends_without_rewriting_existing` cover these guarantees; results are in `system4/tests.log`.

### Q13. What information is kept in hot state?

The selected run contained 17 defects out of 40, and its hot-state representation was **980 bytes**. This demonstrates that the system can retain a compact operational summary instead of repeatedly loading the entire defect history.

The snapshot is in `system4/hot_state.json`. The run output is in `system4/run.log`, and the tests are in `system4/tests.log`.

---

## Synthesis

### Q14. Identify the three layers: Model, Harness, and Orchestration. Name a file or artifact for each.

- **Model:** The model handles reasoning and tool selection during the claims-intake workflow. System 1’s trace, `system1/run_20261202_010301/traces/claim_02_stolen_bike.jsonl`, records the `model/tool` interaction, including four `tool_use` turns followed by `end_turn`. The interaction loop is implemented in `Build a Claims Intake Agent with a stop_reason-Driven Loop/exercises/03-dynamic-decomposition/solution/claims_intake/loop.py`.
- **Harness:** System 3 provides the harness layer through `system3/CLAUDE.md` and the rules under `system3/.claude/rules/`. These artifacts establish project-level instructions and scoped behavioral constraints. The configuration is validated by `system3/validator.log`.
- **Orchestration:** System 4 provides the orchestration layer through `Build a Multi-Shift Quality Monitoring System with Claude Orchestration/04-fork-scratchpad/solution/shift_monitor/pipeline.py`. It coordinates the multi-step shift-monitoring workflow and its execution across the shift run, recorded in `system4/run.log`.

These layers work together, but they are not interchangeable. The model reasons and proposes actions; the harness enforces execution behavior and constraints; orchestration coordinates work across tasks or agents.

### Q15. What is the difference between deterministic enforcement and prompt guidance? Give a concrete example of each.

Deterministic enforcement is implemented in code or configuration that constrains what can actually happen. Prompt guidance communicates desired behavior but does not, by itself, guarantee compliance.

A concrete example of deterministic enforcement is the System 3 deployment skill’s `allowed-tools` list. The skill is given a defined set of read-oriented tools and does not receive `Write` or deployment tools. This is stronger than merely asking the model not to modify files.

A concrete example of prompt guidance is the skill’s instruction to run all three pre-deployment checks and return a single structured pass/fail summary. This tells the model what procedure and output format to follow, but the text itself is not a substitute for tool restrictions or independent validation.

System 1’s stop-reason loop is another enforcement example: the code returns on `end_turn` rather than relying only on an instruction telling the model when to stop.

### Q16. Compare context management in System 2 and System 4 using numbers from both systems.

System 2 manages conversational context by selecting and compressing information before sending it to the model. Its baseline context was **38,708 tokens**, while its assembled context was **16,823 tokens**, a **56.54% reduction**.

System 4 manages operational context by keeping a compact hot-state representation rather than loading the full defect history for every operation. In the recorded run, **17 of 40 defects** were selected, and the hot-state representation was **980 bytes**.

The two systems address different kinds of context. System 2 reduces the token volume of information supplied to a model. System 4 reduces the amount of operational state that needs to be carried forward or loaded. Both prioritize relevant information, but their measurements are not directly comparable: one is measured in tokens and the other in bytes.

### Q17. Give an example of reliability that would not be visible in one run. Cite a test guarantee.

A single successful run cannot establish that recovery behaves correctly across incomplete, completed, empty, or stale state. System 4’s recovery tests check the decision conditions around whether to resume an incomplete manifest or start fresh when the manifest is empty, complete, or older than the 30-minute window.

Another example is the test `test_defects_since_uses_index_and_does_not_load_full_table`, which checks that the recent-defects query uses the index rather than loading the full table. That performance property is not reliably established by observing one output from the query.

The System 4 test results are recorded in `system4/tests.log`.

### Q18. How do blast radius and a kill switch apply to one of these systems? Ground your answer in its tools, enforcement, and state.

System 3’s deployment-check skill limits its blast radius by using a read-only tool allowlist. It can inspect Git state and pull-request checks, but it does not have tools for writing files, pushing changes, or deploying. Its `context: fork` configuration also keeps verbose intermediate investigation output isolated from the main session.

The skill therefore has two useful boundaries: the tool allowlist constrains what actions it can take, and the fork constrains where its intermediate context accumulates. Its output is a structured verdict that the calling session can use to decide whether to proceed.

A practical kill switch is to prevent invocation of the deployment skill or to withhold the downstream authorization to deploy when its verdict is `fail`. The skill itself does not deploy, so a failed check cannot directly trigger a deployment through the skill’s available tools. The actual deployment gate must still be enforced by the surrounding workflow; a textual instruction to stop is not sufficient as the only safeguard.

---

## Honest Assessment

### Q19. What did not go as expected?

System 1 did not match the README’s sample routing distribution: four claims were routed and four escalated, rather than seven routed and one escalated. Three claims expected to route reached the backstop. The run cost was also higher than the README’s approximate sample cost.

System 2’s main evaluation passed all six checks, but the control evaluation failed Q6. Reporting only the main evaluation would therefore give an incomplete picture.

The first failed attempt logs for the final questions are in `system2/run.log`.

### Q20. What are the main limitations of the evidence?

The test results show that the implemented behaviors satisfy the assertions in the available test suites, but they do not prove that the systems are correct for every real-world input or failure mode. For example, `system1/run_20261202_010301/escalations.jsonl` records four backstop escalations; three claims expected to route (claims 1, 4, and 7) were escalated because the model ended without a terminal tool call. In System 2, `system2/run_20261202-005822/eval_control.jsonl` shows Q6 failing when the Case Facts block is removed. These are concrete limits in the observed run and evaluation, not universal performance guarantees.

The next step is to investigate the observed failures, add targeted regression tests, and rerun the systems against representative cases. The evidence should be reported with both successful and unsuccessful results rather than selecting only the strongest metrics.