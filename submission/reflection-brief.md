# Reflection Brief — Harness Engineering Capstone

**Name:** Not provided
**Date:** 2026-12-01

Replace each `→` with your answer. **Every answer cites at least one artifact from your own runs** — a run ID, file path, token count, claim outcome, or test count. Uncited answers do not pass. 3–6 sentences each unless noted. Paste short artifact snippets where they help.

**Environment**

- Model(s): Claude Haiku 4.5 is the configured default for Systems 1 and 2; no live model calls completed. System 4 used its recorded response.
- OS / Python: Windows, Python 3.14.4.
- Approx. API spend: $0. No live API request completed; see `system1/run.log` and `system2/run.log`.

---

## Part 1 — Per-system

### System 1 — Agentic loop

1. **Loop control.** Quote the `stop_reason` sequence from one trace. Name the file and function that decides continue-vs-stop, and how.
    → No trace was produced: System 1 stopped before its first request because `ANTHROPIC_API_KEY` was unset (`system1/run.log`). The controlling function is `claims_intake.loop.run` in `claims_intake/loop.py`: it continues on `tool_use`, returns on `end_turn`, and raises on any other stop reason. The loop tests passed (29 passed; `system1/tests.log`), but an actual stop-reason sequence still needs a live run.

2. **Anti-pattern.** Name one anti-pattern `test_antipatterns.py` checks for. What would break in your run if the loop used it?
    → `test_antipatterns.py` checks that the loop does not use a fixed integer-literal turn cap as its primary stopping mechanism (`system1/tests.log`: 29 passed). Such a cap could stop a valid multi-tool claim before it reaches its terminal routing or escalation tool, or waste calls after useful work is complete. The test verifies the code shape; the missing API key means I could not observe a claim run affected by this anti-pattern (`system1/run.log`).

3. **Tool design.** Pick two tools with overlapping inputs. How do the descriptions prevent misrouting? What did a structured tool error let the agent do that a generic string would not?
    → `request_clarification` and `escalate_to_human` both accept candidate claim types, but their descriptions distinguish a focused, nonterminal question from a terminal handoff; `route_to_adjuster` is terminal only after classification and severity (`claims_intake/tools.py`). The dispatcher serializes errors with `is_error`, `error_category`, and `is_retryable`, giving the agent actionable context to adapt rather than an ambiguous string (`system1/tests.log`: tool tests passed). I could not observe a live recovery from such an error because the API-backed run was blocked (`system1/run.log`).

4. **Your numbers.** Quote the turn count and cost for one claim. How does it differ from the README sample, and why?
    → I cannot quote a valid claim turn count or cost because System 1 did not reach a model call; its run log records the missing-key failure (`system1/run.log`). The suite passed 29 tests (`system1/tests.log`), but that is not a substitute for run metrics. Once the key is configured, use one row in that run's `summary.md` to compare turns and estimated cost with the README sample.

### System 2 — Context strategy

5. **The reduction.** From `budget.json`: baseline tokens, assembled tokens, reduction %. Which section dominates the assembled context, and why keep it verbatim?
    → The transcript loader measured a raw baseline of **47,144 tokens** before the pipeline stopped at case-fact extraction (`system2/run.log`). There is no assembled-token count, reduction percentage, or dominant assembled section because the missing inference backend prevented compression (`system2/run.log`). The design keeps the active issue verbatim because its unresolved turn-by-turn details may affect the next decision; I cannot verify its run-specific size or dominance until `budget.json` is produced.

6. **Summarize vs preserve.** State the rule for what gets summarized vs kept byte-exact, citing your per-section token numbers.
    → The implementation summarizes resolved segments and preserves the active segment byte-exact (`retail_context/compressor.py` and the passing structural tests in `system2/tests.log`). I cannot cite per-section token counts: this run stopped before extraction or compression and created no `budget.json` (`system2/run.log`). After enabling an inference backend, cite that run's `per_section_tokens` values here.

7. **Facts block.** Compare `eval.jsonl` to `eval_control.jsonl`. Which question regressed, and what does that prove?
    → No `eval.jsonl` or `eval_control.jsonl` was produced because inference failed during case-facts extraction (`system2/run.log`). The code's control removes the Case Facts block and evaluates the designated control questions, but naming a regressed question without those outputs would be speculation. The initial and final test runs both show 28 passed and 2 skipped pending run artifacts (`system2/tests.log`).

### System 3 — Claude Code config

8. **Path-scoped rules.** Quote the glob frontmatter from one rule file. Why is it better than a directory-level CLAUDE.md for cross-cutting conventions?
    → The React rule frontmatter declares `src/components/**/*` and `src/pages/**/*` (`system3/.claude/rules/react.md`). This is better for cross-cutting conventions because one rule can match those paths wherever they occur, without loading instructions for every task in one directory. The configuration validator returned `OK` (`system3/validator.log`).

9. **Forked skill.** Quote the `context: fork` and `allowed-tools` lines. What does running forked + read-only buy you? What breaks without it?
    → The skill contains the literal line `context: fork` and an `allowed-tools:` list beginning with `Read`, `Grep`, and `Glob`, followed only by constrained read-only Git/GitHub commands (`system3/.claude/skills/deploy-check/SKILL.md`). Forking keeps verbose inspection out of the parent conversation; read-only tools prevent this check from changing the worktree. Without isolation, output pollutes the main context; without the allowlist, a check could mutate or deploy when it should only report. The validator returned `OK` (`system3/validator.log`).

10. **Scope.** From the validator output: project-level vs user-level scope. Give one example of each from this config.
    → The validator output is `OK` (`system3/validator.log`). Project-level configuration is `./CLAUDE.md` and `.claude/standards/`; user-level configuration is `~/.claude/CLAUDE.md`, which the project file says is personal and not version controlled (`system3/CLAUDE.md`).

### System 4 — Orchestration

11. **Push work down.** Defects the SQL query returned vs warm-tier total. Name the indexed query. Why does the model never see the full history?
    → The recorded shift selected **17 defects** from a warm-tier total of **40** (`system4/run.log`). `WarmStore.defects_since` issues `SELECT * FROM defects WHERE ts > ? ORDER BY ts DESC LIMIT ?`; its timestamp index is tested by `test_defects_since_uses_index_and_does_not_load_full_table` (`system4/tests.log`). SQL filters before prompt construction, so the model sees the relevant slice rather than the full historical table.

12. **Crash recovery.** The resume-vs-fresh decision and its staleness threshold (`recovery.py`). Why is a fresh start with an injected summary sometimes more reliable than resuming?
    → `recovery.decide` resumes an incomplete manifest only if its last step is within **30 minutes**; empty, complete, or older state starts fresh (`shift_monitor/recovery.py`; threshold tests passed in `system4/tests.log`). A fresh run with a compact summary avoids carrying forward stale or partially applied context while retaining completed findings. The recorded Shift C run completed with 17 selected defects (`system4/run.log`), although the recorded-response path does not itself exercise crash recovery.

13. **Small state.** Byte size of your `hot_state.json`. Why does the budget matter for a system run once per shift, indefinitely?
    → The captured `hot_state.json` is **980 bytes** (`system4/hot_state.json`). Keeping hot state small bounds what every fresh shift must load and rewrite, and limits stale context and long-term growth in a system expected to run indefinitely. The tiered-state and size-budget tests passed (`system4/tests.log`).

---

## Part 2 — Synthesis

*Graded on connecting two or more systems. Cite a named file/artifact from each.*

14. **Three layers.** Point to a file/artifact for each layer and justify.
    → Model: `claims_intake/loop.py` controls the model/tool exchange; the tests passed, while the live call was blocked (`system1/tests.log`, `system1/run.log`).
    → Harness: `system3/CLAUDE.md` imports shared standards and its validator returned `OK` (`system3/validator.log`).
    → Orchestration: `shift_monitor/pipeline.py` coordinates a shift; the recorded run selected 17 of 40 defects (`system4/run.log`).

15. **Deterministic vs prompt.** Cite one behavior guaranteed in code (terminal tool, read-only allowlist, atomic write, byte budget) and one guided by prompt. When is each right?
    → Deterministic enforcement: System 4's indexed `defects_since` query filters defects by timestamp, and tests check the SQL path (`system4/tests.log`). Prompt guidance: System 1's `SYSTEM_PROMPT` tells the model when to clarify, classify, assess, route, or escalate (`claims_intake/system_prompt.py`). Enforce invariants and bounded access in code; use prompts for semantic judgment where facts vary. System 1's API run was unavailable, so its prompt behavior is documented but not observed (`system1/run.log`).

16. **Context, two faces.** Compare context management in System 2 (intra-session) and System 4 (cross-session) with cited numbers from both. Same principle, different mechanism — how?
    → System 4 handled cross-shift state by selecting 17 of 40 records and retaining 980 bytes of hot state (`system4/run.log`, `system4/hot_state.json`). System 2 is intended to compress within one conversation, but its own run stopped after measuring a 47,144-token baseline and before producing assembled context (`system2/run.log`). Both designs reduce irrelevant context; one filters and tiers persistent state, while the other summarizes resolved issues and preserves the active thread. A token-reduction comparison requires a successful System 2 run.

17. **Reliability you can't see in one run.** Name one behavior a test guarantees that a single successful run would not reveal. Why does it matter before shipping?
    → System 4 tests guarantee that two hypothesis forks keep independent scratchpads (`system4/tests.log`, test `test_two_forks_produce_independent_scratchpads`). A single successful shift run would not reveal cross-fork leakage. That guarantee matters before shipping because competing investigations must not contaminate one another or the main state.

18. **Blast radius.** Pick one system. What's the blast radius if it misbehaves, and what's the kill switch? Ground it in that system's tools, enforcement points, and state.
    → System 1's blast radius is an incorrect claim queue or unsafe automated routing. Its terminal tools enforce one route or escalation, while the loop's token and wall-clock `Budget` bounds runaway work (`claims_intake/tools.py`, `claims_intake/loop.py`; 29 tests passed in `system1/tests.log`). The operational kill switch is to stop the runner and disable API credentials; the live run was already blocked before any claim could be processed (`system1/run.log`).

---

## Part 3 — Honest assessment

19. **What broke.** One thing that failed first try in your environment, and how you fixed it. (If nothing, what you checked to be sure.)
    → System 2's first full run failed at case-fact extraction because neither `ANTHROPIC_API_KEY` nor the `claude` CLI was available (`system2/run.log`). I checked both backends and confirmed they were absent; there was no safe local workaround that could produce genuine model-dependent evidence. The package installation succeeded and tests ran (`system2/setup.log`, `system2/tests.log`), but the API-backed run remains pending credentials.

20. **What you'd change.** One architectural decision you'd make differently, grounded in what you observed.
    → I would add a deterministic recorded-response mode to System 2 for repeatable CI and offline evidence capture. The current pipeline cannot pass case-fact extraction without an API key or authenticated CLI, so the run stopped before producing `budget.json` or evaluations (`system2/run.log`). The existing tests correctly skip their two artifact-dependent checks until a run exists (`system2/tests.log`); a fixture backend would let those checks run without spending API credits.
