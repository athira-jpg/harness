# System 1 Post-Backstop Run

Run `20261202_010301` used `claude-haiku-4-5-20251001`, processed all eight fixtures, and exited 0. The summary records four routed and four escalated outcomes at an estimated total cost of $0.1295. Claim 6 reached its expected escalation; claims 1, 4, and 7 were escalated by the new missing-terminal backstop despite fixtures expecting routing. All claims therefore have a terminal outcome, but three dispositions differ from fixture expectations.

The full test suite is 30 passed, including `test_terminal_backstop.py`. Run traces, queues, and `escalations.jsonl` are captured alongside `summary.md` in this folder.
