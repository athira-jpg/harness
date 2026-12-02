# Capstone Evidence Index

The canonical evidence folders are at the workspace root as `system1/` through `system4/`; those same four folders and `reflection-brief.md` are packaged at the ZIP root. Test logs preserve verbose pytest output, and run logs include command results and exit status.

- `system1/`: the local solution includes a terminal-outcome backstop and the suite is **30 passed** (`tests.log`). Post-fix run `run_20261202_010301/` processed all 8 claims and exited 0: 4 routed, 4 escalated, estimated cost $0.1295. Claim 6 escalated as expected; claims 1, 4, and 7 were escalated by the backstop even though their fixtures expected routing. The run is complete with terminal outcomes but has three fixture disposition mismatches; see `system1/status.md`.
- `system2/`: successful run `run_20261202-005822/` records 38,708 baseline tokens, 16,823 assembled tokens, 56.54% reduction, 6/6 eval passes, and a Q6 regression in the Case-Facts-stripped control. The post-run test suite passed all 30 tests. See `system2/status.md`.
- `system3/`: 35 passing tests, validator `OK`, copied `CLAUDE.md` and `.claude/` tree.
- `system4/`: 33 passing tests, recorded Shift C run (17 of 40 defects), 980-byte hot state, and scratchpad.
- `environment.log`: Python and redacted API environment status, retained in the workspace evidence directory.

The reflection brief is deliberately marked incomplete where run-specific evidence could not be produced.
